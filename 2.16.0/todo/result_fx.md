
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## fx
### bc breaking
- `torch.fx.passes.splitter_base._SplitterSettingBase` now reads only exact splitter flags from `sys.argv` and never exits the host program ([#205109](https://github.com/pytorch/pytorch/pull/205109))

  Host programs such as Torch-TensorRT keep their own `-h`/`--help`. Abbreviated flags such as `--min-acc` are ignored, a bad value raises `argparse.ArgumentError` instead of `SystemExit: 2`, and `--max-acc-splits` is removed. Spell flags in full or pass values to the constructor.

  Version 2.15:
  ```python
  >>> sys.argv = ["tool", "--min-acc", "3"]
  >>> _SplitterSettingBase().min_acc_module_size
  3
  ```

  Version 2.16:
  ```python
  >>> sys.argv = ["tool", "--min-acc", "3"]
  >>> _SplitterSettingBase().min_acc_module_size
  1
  >>> _SplitterSettingBase(min_acc_module_size=3).min_acc_module_size
  3
  ```
  <!-- REVIEW: private class; bc breaking or devs? -->
### deprecation
- `torch.fx.experimental.symbolic_shapes.constrain_unify` is deprecated; use `torch._check(a == b)` instead ([#202698](https://github.com/pytorch/pytorch/pull/202698))

  It now emits a `FutureWarning`, and unequal plain integers raise `RuntimeError` instead of `AssertionError`.

  Version 2.15:
  ```python
  >>> constrain_unify(5, 6)
  AssertionError: Expected 5 == 6
  ```

  Version 2.16:
  ```python
  >>> constrain_unify(5, 6)
  FutureWarning: `torch.fx.experimental.symbolic_shapes.constrain_unify` is deprecated, please use `torch._check(a == b)` instead.
  RuntimeError: Expected cond to be True, but got False. ...
  >>> torch._check(a == b)  # use instead
  ```
### new features
- Add `torch.fx.Tracer.wrap_aliases` (default `False`) to also leaf `torch.fx.wrap` functions where they are imported with `from ... import` or aliased ([#203608](https://github.com/pytorch/pytorch/pull/203608))
### improvements
- Preserve `torch.fx.traceback.annotate` across graph breaks under `torch.compile`, recompiling per annotation value ([#198959](https://github.com/pytorch/pytorch/pull/198959), [#199954](https://github.com/pytorch/pytorch/pull/199954))
- Support runtime assertions in Inductor's FX wrapper backend ([#199949](https://github.com/pytorch/pytorch/pull/199949))
- Make the deprecated `guard_size_oblivious` a thin wrapper over `guard_or_false`/`guard_or_true` and remove the remaining size-oblivious reasoning from symbolic shapes (the `size_oblivious` arguments of `ShapeEnv` methods, `ShapeEnv.size_like`); `torch._check_is_size` is now equivalent to `torch._check(i >= 0)` ([#205790](https://github.com/pytorch/pytorch/pull/205790))
  <!-- REVIEW: symbolic shapes change in torch.fx.experimental.symbolic_shapes, labeled jit only by mistake; `guard_size_oblivious` already raised the same FutureWarning in 2.15 (verified), but its answers change, so the owner may want bc breaking -->
### bug fixes
- Fix `GraphModule` codegen for keyword arguments named like Python keywords, and unpickling graphs with `cond`, `while_loop`, `scan` or `flex_attention` ([#199930](https://github.com/pytorch/pytorch/pull/199930), [#200792](https://github.com/pytorch/pytorch/pull/200792))
- Fix `torch.fx.wrap` tracing with patches already applied, lazy imports, or imports on other threads ([#201464](https://github.com/pytorch/pytorch/pull/201464), [#202252](https://github.com/pytorch/pytorch/pull/202252), [#205435](https://github.com/pytorch/pytorch/pull/205435))
- Fix `make_fx` misplacing `torch.autocast` blocks in nested pre-dispatch traces, and recursing forever with DTensor ([#205995](https://github.com/pytorch/pytorch/pull/205995), [#202428](https://github.com/pytorch/pytorch/pull/202428))
- Fix `KeyError` and wrong names when re-registering pytree types without `serialized_type_name` ([#202974](https://github.com/pytorch/pytorch/pull/202974))
- Fix wrong dynamic-shape results for `round()` of a `SymInt` with negative `ndigits`, `x < x`, float guards, and stale cached answers ([#199897](https://github.com/pytorch/pytorch/pull/199897), [#201524](https://github.com/pytorch/pytorch/pull/201524), [#202324](https://github.com/pytorch/pytorch/pull/202324), [#202505](https://github.com/pytorch/pytorch/pull/202505), [#203252](https://github.com/pytorch/pytorch/pull/203252), [#203253](https://github.com/pytorch/pytorch/pull/203253), [#205425](https://github.com/pytorch/pytorch/pull/205425))
- Fix Inductor's FX wrapper backend with symbolic extern kernel arguments, dtype views and Triton constexpr arguments ([#200241](https://github.com/pytorch/pytorch/pull/200241), [#201469](https://github.com/pytorch/pytorch/pull/201469), [#204567](https://github.com/pytorch/pytorch/pull/204567))
- Fix the `remove_identity` pass leaving an `nn.Identity` registered under several names ([#196979](https://github.com/pytorch/pytorch/pull/196979))
### performance
- Reinplace `auto_functionalized` outputs of mutable custom ops before decomposition, avoiding extra clones ([#205355](https://github.com/pytorch/pytorch/pull/205355))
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
