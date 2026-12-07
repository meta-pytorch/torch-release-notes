
# Release notes worksheet: fx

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

## fx
### bc breaking
- The FX splitter settings (`torch.fx.passes.splitter_base._SplitterSettingBase`) now read only exact splitter flags from the command line and never exit the host program ([#205109](https://github.com/pytorch/pytorch/pull/205109))

  The splitter settings read optional overrides such as `--min-acc-module-size` from `sys.argv`. Libraries such as Torch-TensorRT create them inside other programs, where they reacted to the host's command line: `-h`/`--help` printed the splitter's help and exited with status 0, a host flag that was a prefix of a splitter flag (such as `--min`) exited with status 2 or was silently taken as the splitter flag, and a bad value for a splitter flag exited with status 2. Now:
  - Shortened splitter flags, such as `--min-acc 3` or `--skip-f`, are ignored instead of applied. Spell the flag in full or pass the value to the constructor.
  - A bad value, such as `--min-acc-module-size auto`, raises `argparse.ArgumentError` from the constructor instead of exiting the program with status 2.
  - `-h` and `--help` are left to the host program.
  - The unused `--max-acc-splits` flag is removed. The `max_acc_splits` constructor argument still works.

  Version 2.15:
  ```python
  >>> import sys
  >>> from torch.fx.passes.splitter_base import _SplitterSettingBase
  >>> sys.argv = ["tool", "--min-acc", "3"]
  >>> _SplitterSettingBase().min_acc_module_size
  3
  >>> sys.argv = ["tool", "--min-acc-module-size", "auto"]
  >>> _SplitterSettingBase()
  tool: error: argument --min-acc-module-size/--min_acc_module_size: invalid int value: 'auto'
  SystemExit: 2
  ```

  Version 2.16:
  ```python
  >>> sys.argv = ["tool", "--min-acc", "3"]
  >>> _SplitterSettingBase().min_acc_module_size
  1
  >>> sys.argv = ["tool", "--min-acc-module-size", "auto"]
  >>> _SplitterSettingBase()
  argparse.ArgumentError: argument --min-acc-module-size/--min_acc_module_size: invalid int value: 'auto'
  ```
  <!-- REVIEW: _SplitterSettingBase is a private class; check whether its command-line flags are public enough for bc breaking or whether this belongs in devs. -->
### deprecation
- `torch.fx.experimental.symbolic_shapes.constrain_unify` is deprecated; use `torch._check(a == b)` instead ([#202698](https://github.com/pytorch/pytorch/pull/202698))

  `constrain_unify` now emits a `FutureWarning` and is implemented as `torch._check(a == b)`. As a result, two unequal plain integers raise `RuntimeError` instead of `AssertionError`.

  Version 2.15:
  ```python
  >>> from torch.fx.experimental.symbolic_shapes import constrain_unify
  >>> constrain_unify(5, 5)
  >>> constrain_unify(5, 6)
  AssertionError: Expected 5 == 6
  ```

  Version 2.16:
  ```python
  >>> constrain_unify(5, 5)
  FutureWarning: `torch.fx.experimental.symbolic_shapes.constrain_unify` is deprecated, please use `torch._check(a == b)` instead.
  >>> constrain_unify(5, 6)
  RuntimeError: Expected cond to be True, but got False. (Could this error message be improved? If so, please report an enhancement request to PyTorch.)
  >>> torch._check(5 == 5)  # use this instead
  ```
### new features
- Add `torch.fx.Tracer.wrap_aliases` (default `False`). When `True`, a function registered with `torch.fx.wrap` in its defining module also becomes a `call_function` leaf where a traced module imports it with `from ... import` or aliases it, instead of being traced into. Set it on a `Tracer` subclass or instance, or on `torch.fx.Tracer` for the whole process ([#203608](https://github.com/pytorch/pytorch/pull/203608))
### improvements
- Preserve `torch.fx.traceback.annotate` annotations across graph breaks under `torch.compile`: a graph break inside `annotate` no longer abandons the frame, and frames compiled while an annotation is active are tagged and recompiled per annotation value ([#198959](https://github.com/pytorch/pytorch/pull/198959))
- Add `torch._inductor.config.trace.provenance_profiler_markers` (`TORCHINDUCTOR_PROVENANCE_PROFILER_MARKERS=1`) to emit an `inductor_provenance:<kernel>:<debug_handle>` profiler event before each kernel launch, tying profiler traces to provenance artifacts ([#200378](https://github.com/pytorch/pytorch/pull/200378))
  <!-- REVIEW: label release notes: fx; check the exact config path -->
- Support runtime assertions (size/stride, NaN and `_assert_async` checks) in Inductor's FX wrapper backend ([#199949](https://github.com/pytorch/pytorch/pull/199949))
### bug fixes
- Fix `GraphModule` recompilation failing with `SyntaxError` when a node has a keyword argument whose name is a Python keyword (such as `from`) or not an identifier ([#199930](https://github.com/pytorch/pytorch/pull/199930))
- Fix unpickling a `GraphModule` that contains `cond`, `while_loop`, `scan`, `associative_scan` or `flex_attention`, which failed with `AssertionError: (Proxy(x_1),) can only be of (Tensor, int, SymInt) ...` ([#200792](https://github.com/pytorch/pytorch/pull/200792))
- Fix a `torch.autocast` block inside a nested `make_fx(..., pre_dispatch=True)` trace being recorded in the outer graph instead of the inner one ([#205995](https://github.com/pytorch/pytorch/pull/205995))
- Fix a trace started while `torch.fx.wrap` patches were already in place recording FX's internal wrapper instead of the original function as the `call_function` target ([#201464](https://github.com/pytorch/pytorch/pull/201464))
- Fix FX symbolic tracing on interpreters with lazy imports, where a lazily imported module's body ran with FX's patches applied (for example failing with `RuntimeError: Unknown type name ...` from `torch.jit.script`), and fix races between a trace's `torch.fx.wrap` patching and module imports on other threads ([#202252](https://github.com/pytorch/pytorch/pull/202252), [#205435](https://github.com/pytorch/pytorch/pull/205435))
- Fix `KeyError` and wrong type names after removing and registering pytree types that have no `serialized_type_name` (for example with `torch.utils._pytree.register_dataclass`) ([#202974](https://github.com/pytorch/pytorch/pull/202974))
- Fix `round(x, ndigits)` on a `SymInt` with negative `ndigits` being dropped under `torch.compile(dynamic=True)`, which made compiled results differ from eager ([#199897](https://github.com/pytorch/pytorch/pull/199897))
- Fix dynamic-shape reasoning deciding comparisons with a constant difference, such as `x < x`, as true without a guard ([#201524](https://github.com/pytorch/pytorch/pull/201524))
- Fix stale dynamic-shape reasoning results after new guards, axioms or narrower value ranges are learned, including `guard_or_true`/`guard_or_false` fallbacks that kept being returned after the answer became provable ([#202505](https://github.com/pytorch/pytorch/pull/202505), [#203252](https://github.com/pytorch/pytorch/pull/203252), [#203253](https://github.com/pytorch/pytorch/pull/203253), [#205425](https://github.com/pytorch/pytorch/pull/205425))
  <!-- REVIEW: these fix internal ShapeEnv caches; check whether they had a user-visible effect under torch.compile or belong in not user facing. -->
- Fix infinite recursion in `make_fx` with DTensor and dynamic shapes when rebuilding SymInts created by sharding propagation ([#202428](https://github.com/pytorch/pytorch/pull/202428))
- Fix stale AOTAutograd cache hits when a frame recompiles under a different `torch.fx.traceback.annotate` value, so joint graph passes that read the annotation see the new value ([#199954](https://github.com/pytorch/pytorch/pull/199954))
- Fix symbolic extern kernel arguments in Inductor's FX wrapper backend by converting them to FX nodes ([#200241](https://github.com/pytorch/pytorch/pull/200241))
- Fix out-of-bounds `as_strided` in compile-time autotuning with unbacked symbols by giving related size hints consistent values ([#200904](https://github.com/pytorch/pytorch/pull/200904))
- Preserve the dtype of dtype-changing views (such as `uint8` to `float8_e4m3fn`) in Inductor's FX wrapper backend ([#201469](https://github.com/pytorch/pytorch/pull/201469))
- Fix the `remove_identity` pre-grad pass leaving `call_module` nodes of an `nn.Identity` registered under several names ([#196979](https://github.com/pytorch/pytorch/pull/196979))
- Fix user-defined Triton kernels launching with the wrong grid or shifted arguments in Inductor's FX wrapper backend when they take constexpr arguments ([#204567](https://github.com/pytorch/pytorch/pull/204567))
- Fix dynamic-shape guards on float-valued expressions (such as `1.0 / sqrt(s0)`) truncating the value to an integer and installing a guard that fails on the very inputs it was created from ([#202324](https://github.com/pytorch/pytorch/pull/202324))
### performance
- Reinplace `auto_functionalized` outputs of mutable custom ops before decomposition, avoiding extra clones ([#205355](https://github.com/pytorch/pytorch/pull/205355))
- Speed up `torch.topk` in compiled code on CUDA for `k` up to 16 over last-dim rows of up to 1024 elements by decomposing it into fused argmax rounds. MoE router shapes run up to about 5x faster. For tied values, the order of the returned indices can differ from eager ([#200740](https://github.com/pytorch/pytorch/pull/200740))
  <!-- REVIEW: The fx label routed this here, but the change is an Inductor decomposition (torch/_inductor/decomposition.py). Consider moving it to inductor. -->
- Speed up `torch.topk` in Inductor-compiled code on CUDA for small `k` (1 to 16) along a last dimension of at most 1024 elements (fp16, bf16 or fp32, `largest=True`, static shapes): Inductor now decomposes it into fused argmax rounds instead of calling the ATen kernel. This mainly helps MoE routers; DeepSeek-V3 routing forward and backward drops from about 150 us to 39 us. Values match eager exactly, but with ties the indices come out lowest index first, so their order can differ from eager ([#200740](https://github.com/pytorch/pytorch/pull/200740))
  <!-- REVIEW: The label says fx, but this only changes Inductor's topk lowering (torch/_inductor/decomposition.py), so it probably belongs in inductor. An earlier land of this PR is in the skip-1 slice; keep only one entry. -->
### docs
### devs
### not user facing
- Unskip torchvision tracing tests on ROCm ([#200067](https://github.com/pytorch/pytorch/pull/200067))
- Classify FX and inductor tests by hardware ([#192746](https://github.com/pytorch/pytorch/pull/192746), [#193248](https://github.com/pytorch/pytorch/pull/193248), [#193269](https://github.com/pytorch/pytorch/pull/193269), [#193251](https://github.com/pytorch/pytorch/pull/193251), [#193271](https://github.com/pytorch/pytorch/pull/193271), [#191722](https://github.com/pytorch/pytorch/pull/191722))
- Fix invalid escape warnings in tests ([#200597](https://github.com/pytorch/pytorch/pull/200597))
- Skip `test_optimize_for_inference_cpu_torchvision` under Dynamo ([#203584](https://github.com/pytorch/pytorch/pull/203584))
- Ignore incidental cuBLASLt capture checks in an FX profiler test ([#203742](https://github.com/pytorch/pytorch/pull/203742))
- Store the `item()` memo on C++ fake tensors ([#203090](https://github.com/pytorch/pytorch/pull/203090))
- Cache symbol replacement results by replacement and range versions ([#203251](https://github.com/pytorch/pytorch/pull/203251))
- Preserve sparse functorch batched wrappers in fake tensor snapshots ([#204957](https://github.com/pytorch/pytorch/pull/204957))
### security
