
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## profiler
### bc breaking
- Each profiler session now decides for itself whether to trace the GPU ([#202625](https://github.com/pytorch/pytorch/pull/202625))

  In 2.15 the first session in a process decided for every later one. After a CPU-only first session, later sessions that asked for `ProfilerActivity.CUDA` recorded no GPU events. After a CUDA session, later CPU-only sessions still recorded CUDA runtime events such as `cudaLaunchKernel`. Each session now records only the activities it asks for. CPU-only sessions never record device runtime or driver events (CUDA, HIP or XPU), so filters such as `{ProfilerActivity.CPU: ["CUDA_RUNTIME"]}` return nothing; request them under the device activity instead, as in `{ProfilerActivity.CUDA: ["CUDA_RUNTIME"]}`. `toggle_collection_dynamic(True, [ProfilerActivity.CUDA])` on a stopped profiler no longer turns on GPU tracing for later sessions, and toggling `ProfilerActivity.CPU` on in a session that doesn't collect CPU now warns instead of crashing.

  Version 2.15:
  ```python
  with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]):
      model(x)
  with profile(activities=[ProfilerActivity.CPU]) as prof:
      model(x)  # prof.events() includes cudaLaunchKernel
  ```

  Version 2.16:
  ```python
  with profile(activities=[ProfilerActivity.CPU]) as prof:
      model(x)  # no CUDA runtime events, even after a CUDA session
  with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: ["CUDA_RUNTIME"]}]) as prof:
      model(x)  # cudaLaunchKernel, no GPU kernels
  ```
- `export_chrome_trace` now raises when it cannot write, and keeps the trace for a retry ([#203080](https://github.com/pytorch/pytorch/pull/203080))

  Previously a failed export only logged `Failed to open '...'`, and a retry raised `RuntimeError: Trace is already saved.` It now raises `RuntimeError: Failed to save trace to '<path>': <reason>`, and a later export to a writable path succeeds. Compressed exports still raise `OSError`, but no longer consume the trace. Create the directory first or catch the error.

  Version 2.15:
  ```python
  >>> prof.export_chrome_trace("/nonexistent_dir/trace.json")  # logs an error and returns
  >>> prof.export_chrome_trace("trace.json")
  RuntimeError: Trace is already saved.
  ```

  Version 2.16:
  ```python
  >>> prof.export_chrome_trace("/nonexistent_dir/trace.json")
  RuntimeError: Failed to save trace to '/nonexistent_dir/trace.json': No such file or directory
  >>> prof.export_chrome_trace("trace.json")  # writes the trace
  ```
- Cuspy (`torch.profiler.CuspyConfig`) now requires a PyTorch build with CUDA 13.5 or newer and libcupti 13.5 or newer ([#203609](https://github.com/pytorch/pytorch/pull/203609))

  In 2.15 Cuspy checked only for libcupti 13.3+, which a newer `cupti-python` wheel could satisfy on CUDA 13.2 builds, where Cuspy could hang. On the default CUDA 13.2 and the CUDA 13.4 wheels, Cuspy now stays off and logs `Cuspy observer unavailable: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2` when the profile starts; an older libcupti logs `Cuspy requires libcupti >= 130500; ...`. The profile still runs, but `export_chrome_trace` warns `Cuspy observer unavailable; skipping chrome trace export` and writes no file. Install the CUDA 13.5 wheels to keep using Cuspy.

  Version 2.15 (CUDA 13.2 wheel with `cupti-python` 13.5):
  ```python
  >>> from torch.profiler import profile, ProfilerActivity, ProfilerActivityConfig, CuspyConfig
  >>> cfg = ProfilerActivityConfig(profiler_configs=[CuspyConfig()])
  >>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cfg}]) as prof:
  ...     torch.ones(1024, device="cuda").sum()
  # Cuspy starts
  ```

  Version 2.16 (same setup):
  ```python
  >>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cfg}]) as prof:
  ...     torch.ones(1024, device="cuda").sum()
  W... Cuspy observer unavailable: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2
  >>> prof.export_chrome_trace("trace.json")
  UserWarning: Cuspy observer unavailable; skipping chrome trace export
  ```
  ```bash
  pip install torch --index-url https://download.pytorch.org/whl/cu135
  ```
### deprecation
- `with_modules=False` now warns in `torch.profiler.profile` and `torch.autograd.profiler.profile` ([#202437](https://github.com/pytorch/pytorch/pull/202437))

  `with_modules` was deprecated in 2.15, but only `True` warned. Any value now emits `FutureWarning: with_modules is deprecated and will be removed in a future release; stop passing it.` Remove it; `with_stack=True` records `nn.Module` events in eager mode.

  Version 2.15:
  ```python
  with torch.profiler.profile(with_modules=False):  # no warning
  ```

  Version 2.16:
  ```python
  with torch.profiler.profile(with_modules=False):  # FutureWarning
  with torch.profiler.profile():  # no warning
  ```
### new features
- Export Zstandard-compressed Chrome traces by passing a `.zst` path to `export_chrome_trace`. It is faster than gzip and needs `zstandard` or `pyzstd`; without either it raises `ImportError` (2.15 wrote uncompressed JSON to the path) ([#200614](https://github.com/pytorch/pytorch/pull/200614))
### improvements
- Add `XPU_SYNC` events and overhead API ids to XPU traces, and limit `XPU_DRIVER` to launches and memory ops ([#200960](https://github.com/pytorch/pytorch/pull/200960), [#202384](https://github.com/pytorch/pytorch/pull/202384), [#204080](https://github.com/pytorch/pytorch/pull/204080))
- Report the ROCm runtime's fill and copy kernels (`__amd_rocclr_*`) as `gpu_memset`/`gpu_memcpy` events with memset and memcpy names, as on CUDA, and record grid and block sizes for kernels without a launch call, such as HIP graph replays ([#200296](https://github.com/pytorch/pytorch/pull/200296))
- Read CUDA event graph node IDs from CUPTI 13.5 in Cuspy ([#206322](https://github.com/pytorch/pytorch/pull/206322))
### bug fixes
- Fix a segfault at exit when a profiler is left running, including with `profile_all_threads`, and ROCm profiler crashes during trace processing and teardown ([#195837](https://github.com/pytorch/pytorch/pull/195837), [#201655](https://github.com/pytorch/pytorch/pull/201655), [#201177](https://github.com/pytorch/pytorch/pull/201177), [#199973](https://github.com/pytorch/pytorch/pull/199973))
- Fix wrong timestamps for CPU events that end after the trace stops, on Windows and macOS builds without Kineto, and for events recorded before clock calibration ([#206299](https://github.com/pytorch/pytorch/pull/206299), [#206495](https://github.com/pytorch/pytorch/pull/206495), [#202270](https://github.com/pytorch/pytorch/pull/202270))
- Fix `record_shapes=True` attaching the wrong inputs and collective metadata to later ops after an op takes a tensor with inaccessible data, such as a CUDA graph tree output or an activation checkpointing placeholder ([#200964](https://github.com/pytorch/pytorch/pull/200964))
- Fix CUDA event-record correlation with CUDA 13 and hangs on older drivers ([#202133](https://github.com/pytorch/pytorch/pull/202133))
- Fix compressed exports dropping files Kineto writes next to the trace, wrong `External id`s on XPU events in the Python exporter, Cuspy buffer decoding and `.pftrace` exports, and a spurious `Unknown activity type` warning ([#202449](https://github.com/pytorch/pytorch/pull/202449), [#202219](https://github.com/pytorch/pytorch/pull/202219), [#204196](https://github.com/pytorch/pytorch/pull/204196), [#205783](https://github.com/pytorch/pytorch/pull/205783), [#206570](https://github.com/pytorch/pytorch/pull/206570), [#202249](https://github.com/pytorch/pytorch/pull/202249))
- Fix expandable segments in the memory visualizer timeline ([#199348](https://github.com/pytorch/pytorch/pull/199348))
### performance
- Reduce profiler overhead per op, with `record_shapes=True`, and from CUDA runtime and driver API records ([#205175](https://github.com/pytorch/pytorch/pull/205175), [#205302](https://github.com/pytorch/pytorch/pull/205302), [#205183](https://github.com/pytorch/pytorch/pull/205183))
### docs
### devs
- Remove the no-op `adjust_profiler_step` argument of `_ExperimentalConfig` (now a `TypeError`). Later arguments move up one position, so pass them by keyword. Pickles from 2.15 no longer load ([#202132](https://github.com/pytorch/pytorch/pull/202132))
- Deprecate `_ExtraFields_TorchOp.allow_tf32_cublas` (removal in 2.18); it now reports the setting from the start of the session. Use `torch.backends.cuda.matmul.fp32_precision` instead ([#205209](https://github.com/pytorch/pytorch/pull/205209))
### not user facing
- Add private, experimental `torch.profiler.profile._toggle_stack_collection()` to stop Python stack collection partway through a session ([#204076](https://github.com/pytorch/pytorch/pull/204076), [#203632](https://github.com/pytorch/pytorch/pull/203632)) and `_stop_collection()`/`_finalize()` to end a trace before processing it ([#205581](https://github.com/pytorch/pytorch/pull/205581))
- Prepare the Kineto sources for linting and their move into the profiler directory, and move dynolog to `third_party` ([#199807](https://github.com/pytorch/pytorch/pull/199807), [#200943](https://github.com/pytorch/pytorch/pull/200943), [#200966](https://github.com/pytorch/pytorch/pull/200966), [#202105](https://github.com/pytorch/pytorch/pull/202105))
- Add a `pytorch.wait_counter.profiler.trace_finalization` wait counter ([#200571](https://github.com/pytorch/pytorch/pull/200571))
- Register the MTIA memory tracer only when an MTIA device is present ([#204631](https://github.com/pytorch/pytorch/pull/204631))
- Keep early hardware event sampling subscriber-scoped in Cuspy ([#205163](https://github.com/pytorch/pytorch/pull/205163))
- Test-only changes ([#202107](https://github.com/pytorch/pytorch/pull/202107), [#204041](https://github.com/pytorch/pytorch/pull/204041), [#204787](https://github.com/pytorch/pytorch/pull/204787), [#205861](https://github.com/pytorch/pytorch/pull/205861), [#205959](https://github.com/pytorch/pytorch/pull/205959))
- Add the new in-tree Kineto location to build, lint and hipify paths ahead of the Kineto move ([#201490](https://github.com/pytorch/pytorch/pull/201490))
### security
