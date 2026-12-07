
# Release notes worksheet: profiler

**This worksheet is an AI-generated draft.** An agent sorted every PR below
and wrote the entries; it has not been reviewed by the area's owners yet. You
know this area better than the draft does. Please:

1. Check each entry is in the right section and says what users will see.
   Fix wording freely; rewrite anything that is wrong.
2. Resolve every `<!-- REVIEW: ... -->` comment, then delete it. Each one names
   something the agent could not verify.
3. Give BC-breaking changes and deprecations the most care: each needs what
   changed, who is affected, how to migrate, and before/after code that was
   actually run. See the [contribution guidelines](https://docs.google.com/document/d/14OmgGBr1w6gl1VO47GGGdwrIaUNr92DFhQbY_NEk8mQ/edit#heading=h.a9htwgvvec1m).
4. Skim `### not user facing`: promote anything users will notice.
5. Move PRs that belong to another area to `2.16.0/miscategorized.md`.
6. When you are done, move this file from `todo/` to `done/` and open a pull
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## profiler
### bc breaking
- `export_chrome_trace` now raises when it cannot write the trace file, and the trace stays available for another export ([#203080](https://github.com/pytorch/pytorch/pull/203080))

  Previously, exporting to a path that Kineto could not write, such as one in a directory that does not exist, logged `Failed to open '...'` and returned normally without writing anything. The trace was still marked saved, so a retry to a valid path raised `RuntimeError: Trace is already saved.` Uncompressed exports now raise `RuntimeError: Failed to save trace to '<path>': <reason>`. Compressed (`.gz`, `.zst`) exports and `use_python_export=True` still raise `OSError` (`FileNotFoundError` for a missing directory), but no longer consume the trace or replace an existing file. Code that relied on a failed export returning normally must create the directory first or catch the error.

  Version 2.15:
  ```python
  >>> prof.export_chrome_trace("/nonexistent_dir/trace.json")  # logs an error, returns None
  >>> prof.export_chrome_trace("trace.json")
  RuntimeError: Trace is already saved.
  ```

  Version 2.16:
  ```python
  >>> prof.export_chrome_trace("/nonexistent_dir/trace.json")
  RuntimeError: Failed to save trace to '/nonexistent_dir/trace.json': No such file or directory
  >>> prof.export_chrome_trace("trace.json")  # succeeds
  ```
- Each profiler session now decides for itself whether to trace the GPU, instead of the first session in the process deciding for every later one ([#202625](https://github.com/pytorch/pytorch/pull/202625))

  Previously, if the first session in a process profiled only the CPU, later sessions that asked for CUDA, ROCm or XPU activities recorded no device events. If the first session traced a device, later CPU-only sessions kept tracing it. Now:
  - CPU-only sessions never record device runtime or driver events (CUDA, HIP or XPU). Filters such as `{ProfilerActivity.CPU: ["CUDA_RUNTIME"]}` are still accepted but return nothing; add `ProfilerActivity.CUDA` (or `XPU`) to the session to get those events.
  - `prof.toggle_collection_dynamic(True, [ProfilerActivity.CUDA])` (or `XPU`) starts device tracing only in a running session that already traces that device. It no longer turns device tracing on in a CPU-only session or after the session has stopped.
  - `prof.toggle_collection_dynamic(True, [ProfilerActivity.CPU])` in a session that does not collect CPU events now logs a warning and does nothing, instead of segfaulting.
  - On XPU, a CPU-only process no longer initializes PTI, and calling `profile()` or `supported_activities()` before an HPU or MTIA backend loads no longer hides that device for the rest of the process.

  Version 2.15:
  ```python
  with profile(activities=[ProfilerActivity.CPU]):
      model(x)
  with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof:
      model(x)  # no CUDA kernel events recorded
  ```

  Version 2.16:
  ```python
  with profile(activities=[ProfilerActivity.CPU]):
      model(x)
  with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof:
      model(x)  # CUDA kernel events recorded
  ```
  <!-- REVIEW: needs a GPU, so the before/after example was not run; confirm the symptoms, especially the CUDA_RUNTIME filter and toggle_collection_dynamic changes. -->
- Remove the `adjust_profiler_step` argument of the experimental `torch._C._profiler._ExperimentalConfig`, which was a deprecated no-op in 2.15 ([#202132](https://github.com/pytorch/pytorch/pull/202132))

  Passing it now raises `TypeError: __init__(): incompatible constructor arguments`. Delete the argument. Arguments that followed it in positional calls move up one position, so pass `_ExperimentalConfig` arguments by keyword. Pickled `_ExperimentalConfig` objects from 2.15 and earlier no longer load: they raise `RuntimeError: Unrecognized _ExperimentalConfig state with 12 values. Pickles from older PyTorch versions are not supported.` The same change fixes pickling and copying, which turned performance event names such as `event1` into `b'event1'`.

  Version 2.15:
  ```python
  >>> _ExperimentalConfig(adjust_profiler_step=True)
  <torch._C._profiler._ExperimentalConfig object at 0x...>
  ```

  Version 2.16:
  ```python
  >>> _ExperimentalConfig(adjust_profiler_step=True)
  TypeError: __init__(): incompatible constructor arguments. ...
  >>> _ExperimentalConfig()
  <torch._C._profiler._ExperimentalConfig object at 0x...>
  ```
### deprecation
- Passing `with_modules=False` to `torch.profiler.profile` or `torch.autograd.profiler.profile` now warns too ([#202437](https://github.com/pytorch/pytorch/pull/202437))

  `with_modules` was deprecated in 2.15, but only `with_modules=True` warned, so code that passed `False` (as some libraries do by default) would break without notice when the argument is removed. The argument now defaults to `None`, and any other value emits `FutureWarning: with_modules is deprecated and will be removed in a future release; stop passing it.` at the caller's line. Stop passing the argument; use `with_stack=True` to record `nn.Module` events for eager models.

  Version 2.15:
  ```python
  with torch.profiler.profile(with_modules=False) as prof:  # no warning
      model(x)
  ```

  Version 2.16:
  ```python
  with torch.profiler.profile() as prof:  # passing with_modules at all emits a FutureWarning
      model(x)
  ```
- `_ExtraFields_TorchOp.allow_tf32_cublas` in the experimental event tree is deprecated and will be removed in 2.18 ([#205209](https://github.com/pytorch/pytorch/pull/205209))

  It now reports the TF32 matmul setting from when profiling started and emits `UserWarning: _ExtraFields_TorchOp.allow_tf32_cublas is deprecated as of PyTorch 2.16 and will be removed in 2.18.` Read `torch.backends.cuda.matmul.fp32_precision` instead. Reading the setting once per session, instead of at every op, also cuts profiler overhead by about 1%.

  Version 2.15:
  ```python
  tf32 = node.extra_fields.allow_tf32_cublas
  ```

  Version 2.16:
  ```python
  tf32 = torch.backends.cuda.matmul.fp32_precision == "tf32"
  ```
  <!-- REVIEW: this is a torch._C API reached through experimental_event_tree(); confirm it belongs in the published notes and that the fp32_precision comparison is the right replacement. -->
### new features
- Export Chrome traces with Zstandard compression by giving `export_chrome_trace` a path ending in `.zst`. It is much faster than gzip at a similar size, works with Kineto export, `use_python_export=True` and Cuspy's Chrome JSON export, and needs the optional `zstandard` or `pyzstd` package ([#200614](https://github.com/pytorch/pytorch/pull/200614))
### improvements
- Record XPU synchronization events (the `XPU_SYNC` activity type) in XPU profiler traces ([#200960](https://github.com/pytorch/pytorch/pull/200960))
- Read CUDA event graph node IDs directly from CUPTI 13.5 in the Cuspy backend; with older drivers, Cuspy omits CUDA event graph-node spans and annotations instead of guessing them ([#206322](https://github.com/pytorch/pytorch/pull/206322))
- On ROCm, collect kernel grid and block sizes in profiler traces from the dispatch record, so graph-replayed and runtime fill/copy kernels carry them, and report the runtime's fill/copy kernels (`__amd_rocclr_fill*`, `__amd_rocclr_copyBuffer*`) as `gpu_memset`/`gpu_memcpy` events with byte counts, as on CUDA ([#200296](https://github.com/pytorch/pytorch/pull/200296))
  <!-- REVIEW: the PR notes these kernels are renamed, changing `key_averages()` keys and `FunctionEvent.name` on ROCm, and Tensile GEMM runtime events now report `grid` in workgroups; decide whether this needs a BC-breaking entry (not run: needs ROCm). -->
- Add an `overhead api id` metadata field to XPU profiler instrumentation-overhead events, naming the Level Zero API call that caused the overhead ([#202384](https://github.com/pytorch/pytorch/pull/202384))
- Limit the XPU profiler's `XPU_DRIVER` activity to kernel launches and memory operations, dropping noisy driver calls and the synchronization events that `XPU_SYNC` already covers ([#204080](https://github.com/pytorch/pytorch/pull/204080))
### bug fixes
- Fix a segfault at interpreter exit when a profiler is left running, for example after an exception between `profile.start()` and `profile.stop()`, including with `profile_all_threads` ([#195837](https://github.com/pytorch/pytorch/pull/195837), [#201655](https://github.com/pytorch/pytorch/pull/201655))
- Fix `record_shapes=True` silently misattributing shapes and collective metadata to later ops, with `Exception in RecordFunction callback` in the log, when an op's input is a metadata-only placeholder tensor, as used by CUDA graph trees and activation checkpointing ([#200964](https://github.com/pytorch/pytorch/pull/200964))
- Fix CPU events ending after the trace end, with negative or stretched durations, when other threads keep recording during profiler teardown ([#206299](https://github.com/pytorch/pytorch/pull/206299))
- Fix inconsistent event times for unfinished events in builds without Kineto ([#206495](https://github.com/pytorch/pytorch/pull/206495))
- Keep the extra files Kineto writes next to the trace when exporting to a `.gz` or `.zst` path, as an uncompressed export does ([#202449](https://github.com/pytorch/pytorch/pull/202449))
- Stop warning `Unknown activity type (), assuming CPU device` for collective communication events ([#202219](https://github.com/pytorch/pytorch/pull/202219))
- Fix the Python Chrome trace exporter (`use_python_export=True`) attaching an `External id` to unlinked XPU runtime and driver events, which linked them to unrelated CPU events in trace viewers ([#204196](https://github.com/pytorch/pytorch/pull/204196))
- Fix the "Active Cached Segment Timeline" in the memory visualizer drawing expandable segments from the final snapshot and losing their creation stacks ([#199348](https://github.com/pytorch/pytorch/pull/199348))
- Fix Cuspy decoding older buffered records with the wrong layout when activities are reconfigured ([#205783](https://github.com/pytorch/pytorch/pull/205783)) and overflowing above 2 GiB of CPU event arguments when exporting `.pftrace` ([#206570](https://github.com/pytorch/pytorch/pull/206570))
- Check rocprofiler-sdk return codes and fix `RocprofLogger` teardown in the ROCm profiler backend ([#199973](https://github.com/pytorch/pytorch/pull/199973))
- Restore CUDA event-record correlation in profiler traces for builds with CUDA 13.0 or newer, and enable CUDA event device timestamps only with CUPTI and a driver that support 13.4, avoiding hangs on older stacks ([#202133](https://github.com/pytorch/pytorch/pull/202133))
- Report ROCm runtime fill and copy kernels (`__amd_rocclr_fill*`, `__amd_rocclr_copyBuffer*`) as `gpu_memset` and `gpu_memcpy` events, as on CUDA, and take kernel grid and block sizes from dispatch records, so graph-replayed kernels and Tensile GEMMs report correct dimensions ([#200296](https://github.com/pytorch/pytorch/pull/200296))
  <!-- REVIEW: On ROCm this renames fill/copy events (it changes `key_averages()` keys and `FunctionEvent.name`) and reports `grid` in workgroups; check whether it belongs in bc breaking. Needs ROCm to verify. -->
- Keep exact GPU stage durations and the Chrome trace's top-level metadata (such as `distributedInfo` and `deviceProperties`) in Cuspy `.pftrace` exports ([#202249](https://github.com/pytorch/pytorch/pull/202249))
- Fix profiler timestamps taken just before clock calibration finished being converted to 0, and use the true median clock offset when converting approximate timestamps to Unix time ([#202270](https://github.com/pytorch/pytorch/pull/202270))
- Fix a crash in the ROCm profiler during trace processing when asynchronous callbacks append activity records concurrently ([#201177](https://github.com/pytorch/pytorch/pull/201177))
### performance
- Reduce per-op profiler overhead by building `evaluate_function` record names more cheaply (about 4% less overhead on one model) ([#205175](https://github.com/pytorch/pytorch/pull/205175)) and by storing scalar-list inputs by value with `record_shapes=True` (about 5% less overhead per training step) ([#205302](https://github.com/pytorch/pytorch/pull/205302))
- Reduce CUDA profiling overhead by no longer collecting CUPTI records for runtime and driver APIs that launch no GPU work and are already hidden from traces ([#205183](https://github.com/pytorch/pytorch/pull/205183))
### docs
### devs
### not user facing
- Add private, experimental `torch.profiler.profile._toggle_stack_collection()` to stop Python stack collection partway through a session ([#204076](https://github.com/pytorch/pytorch/pull/204076), [#203632](https://github.com/pytorch/pytorch/pull/203632)) and `_stop_collection()`/`_finalize()` to end a trace before processing it ([#205581](https://github.com/pytorch/pytorch/pull/205581))
  <!-- REVIEW: #204076 is labeled release notes: profiler; these are private experimental APIs, so they were kept out of the published notes. Promote them if you want them announced. -->
- Prepare the Kineto sources for linting and their move into the profiler directory, and move dynolog to `third_party` ([#199807](https://github.com/pytorch/pytorch/pull/199807), [#200943](https://github.com/pytorch/pytorch/pull/200943), [#200966](https://github.com/pytorch/pytorch/pull/200966), [#202105](https://github.com/pytorch/pytorch/pull/202105))
- Add a `pytorch.wait_counter.profiler.trace_finalization` wait counter ([#200571](https://github.com/pytorch/pytorch/pull/200571))
- Register the MTIA memory tracer only when an MTIA device is present ([#204631](https://github.com/pytorch/pytorch/pull/204631))
- Keep early hardware event sampling subscriber-scoped in Cuspy ([#205163](https://github.com/pytorch/pytorch/pull/205163))
- Test-only changes ([#202107](https://github.com/pytorch/pytorch/pull/202107), [#204041](https://github.com/pytorch/pytorch/pull/204041), [#204787](https://github.com/pytorch/pytorch/pull/204787), [#205861](https://github.com/pytorch/pytorch/pull/205861), [#205959](https://github.com/pytorch/pytorch/pull/205959))
- Add the new in-tree Kineto location to build, lint and hipify paths ahead of the Kineto move ([#201490](https://github.com/pytorch/pytorch/pull/201490))
### security
