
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

  Previously the first session decided for all later ones, so a CPU-only first session left later GPU sessions with no device events. CPU-only sessions now never record device runtime or driver events, so filters such as `{ProfilerActivity.CPU: ["CUDA_RUNTIME"]}` return nothing; add `ProfilerActivity.CUDA` (or `XPU`). `toggle_collection_dynamic` no longer starts device tracing in a CPU-only or stopped session.

  Version 2.15:
  ```python
  with profile(activities=[ProfilerActivity.CPU]):
      model(x)  # CUDA runtime events if an earlier session traced CUDA
  ```

  Version 2.16:
  ```python
  with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]):
      model(x)  # CUDA runtime events
  ```
  <!-- REVIEW: Not run (needs a GPU); confirm the symptoms. -->
- `export_chrome_trace` now raises when it cannot write, and keeps the trace for a retry ([#203080](https://github.com/pytorch/pytorch/pull/203080))

  Previously a failed export only logged `Failed to open '...'`, and a retry raised `RuntimeError: Trace is already saved.` It now raises `RuntimeError: Failed to save trace to '<path>': <reason>`. Compressed exports still raise `OSError`, but no longer consume the trace. Create the directory first or catch the error.

  Version 2.15:
  ```python
  >>> prof.export_chrome_trace("/nonexistent_dir/trace.json")
  >>> prof.export_chrome_trace("trace.json")
  RuntimeError: Trace is already saved.
  ```

  Version 2.16:
  ```python
  >>> prof.export_chrome_trace("/nonexistent_dir/trace.json")
  RuntimeError: Failed to save trace to '/nonexistent_dir/trace.json': No such file or directory
  ```
- Cuspy (`torch.profiler.CuspyConfig`) now requires a PyTorch build with CUDA 13.5 or newer and libcupti 13.5 or newer ([#203609](https://github.com/pytorch/pytorch/pull/203609))

  In 2.15 Cuspy checked only for libcupti 13.3+, which a newer `cupti-python` wheel could satisfy on CUDA 13.2 builds, where Cuspy could hang. On the default CUDA 13.2 and the CUDA 13.4 wheels, starting a Cuspy profile now raises `RuntimeError: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2`, and an older libcupti raises `RuntimeError: Cuspy requires libcupti >= 130500; ...`. CUDA graph Python launch stacks (`annotation_config={"record_py_stacks": True}`) have the same requirement. Install the CUDA 13.5 wheels to keep using Cuspy.

  Version 2.15:
  ```python
  >>> from torch.profiler import profile, ProfilerActivity, ProfilerActivityConfig, CuspyConfig
  >>> cfg = ProfilerActivityConfig(profiler_configs=[CuspyConfig()])
  >>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cfg}]):
  ...     torch.ones(1024, device="cuda").sum()
  # profiles on a CUDA 13.2 build with libcupti >= 13.3
  ```

  Version 2.16:
  ```python
  >>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cfg}]):
  ...     torch.ones(1024, device="cuda").sum()
  RuntimeError: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2
  ```
  ```bash
  pip install torch --index-url https://download.pytorch.org/whl/cu135
  ```
  <!-- REVIEW: Cuspy profiler API floor change labeled releng; example not run (needs a CUDA GPU), error text from torch/profiler/_cuspy/core.py on release/2.16; confirm it surfaces at profile start -->
### deprecation
- `with_modules=False` now warns in `torch.profiler.profile` and `torch.autograd.profiler.profile` ([#202437](https://github.com/pytorch/pytorch/pull/202437))

  `with_modules` was deprecated in 2.15, but only `True` warned. Any value now emits `FutureWarning: with_modules is deprecated and will be removed in a future release; stop passing it.` Remove it; `with_stack=True` records `nn.Module` events in eager mode.

  Version 2.15:
  ```python
  with torch.profiler.profile(with_modules=False):  # no warning
  ```

  Version 2.16:
  ```python
  with torch.profiler.profile():  # passing with_modules warns
  ```
### new features
- Export Zstandard-compressed Chrome traces by passing a `.zst` path to `export_chrome_trace`; it is faster than gzip and needs `zstandard` or `pyzstd` ([#200614](https://github.com/pytorch/pytorch/pull/200614))
### improvements
- Add `XPU_SYNC` events and overhead API ids to XPU traces, and limit `XPU_DRIVER` to launches and memory ops ([#200960](https://github.com/pytorch/pytorch/pull/200960), [#202384](https://github.com/pytorch/pytorch/pull/202384), [#204080](https://github.com/pytorch/pytorch/pull/204080))
- Report ROCm fill and copy kernels as `gpu_memset`/`gpu_memcpy`, and take kernel dimensions from dispatch records ([#200296](https://github.com/pytorch/pytorch/pull/200296))
  <!-- REVIEW: Renames ROCm fill/copy events in `key_averages()`; bc breaking? Needs ROCm. -->
- Read CUDA event graph node IDs from CUPTI 13.5 in Cuspy ([#206322](https://github.com/pytorch/pytorch/pull/206322))
### bug fixes
- Fix crashes at exit with a running profiler and in the ROCm profiler ([#195837](https://github.com/pytorch/pytorch/pull/195837), [#201655](https://github.com/pytorch/pytorch/pull/201655), [#201177](https://github.com/pytorch/pytorch/pull/201177), [#199973](https://github.com/pytorch/pytorch/pull/199973))
- Fix wrong event timestamps at teardown and clock calibration ([#206299](https://github.com/pytorch/pytorch/pull/206299), [#206495](https://github.com/pytorch/pytorch/pull/206495), [#202270](https://github.com/pytorch/pytorch/pull/202270))
- Fix `record_shapes=True` misattributing shapes with placeholder tensors ([#200964](https://github.com/pytorch/pytorch/pull/200964))
- Fix CUDA event-record correlation with CUDA 13 and hangs on older drivers ([#202133](https://github.com/pytorch/pytorch/pull/202133))
- Fix compressed, Python and Cuspy trace exports, and a spurious activity-type warning ([#202449](https://github.com/pytorch/pytorch/pull/202449), [#202219](https://github.com/pytorch/pytorch/pull/202219), [#204196](https://github.com/pytorch/pytorch/pull/204196), [#205783](https://github.com/pytorch/pytorch/pull/205783), [#206570](https://github.com/pytorch/pytorch/pull/206570), [#202249](https://github.com/pytorch/pytorch/pull/202249))
- Fix expandable segments in the memory visualizer timeline ([#199348](https://github.com/pytorch/pytorch/pull/199348))
### performance
- Reduce per-op and CUDA profiling overhead ([#205175](https://github.com/pytorch/pytorch/pull/205175), [#205302](https://github.com/pytorch/pytorch/pull/205302), [#205183](https://github.com/pytorch/pytorch/pull/205183))
### docs
### devs
- Remove the no-op `adjust_profiler_step` argument of `_ExperimentalConfig` (now a `TypeError`); older pickles no longer load ([#202132](https://github.com/pytorch/pytorch/pull/202132))
- Deprecate `_ExtraFields_TorchOp.allow_tf32_cublas` (removal in 2.18); use `torch.backends.cuda.matmul.fp32_precision` instead ([#205209](https://github.com/pytorch/pytorch/pull/205209))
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
