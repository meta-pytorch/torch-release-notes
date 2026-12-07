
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
- [fx] Add Tracer.wrap_aliases: opt in to leaf from-imported torch.fx.wrap functions (#203608) ([#203608](https://github.com/pytorch/pytorch/pull/203608))
- [fx] Make splitter settings read only exact flags and never exit the host program ([#205109](https://github.com/pytorch/pytorch/pull/205109))
### deprecation
### new features
### improvements
### bug fixes
- [pytree] Keep type names correct when a pytree type is removed or registered again ([#202974](https://github.com/pytorch/pytorch/pull/202974))
- [subgraph-ac] Accept Proxy operands in validate_subgraph_args_types ([#200792](https://github.com/pytorch/pytorch/pull/200792))
- [fx] Record a torch.autocast block in the innermost pre-dispatch trace ([#205995](https://github.com/pytorch/pytorch/pull/205995))
### performance
### docs
### devs
### Untopiced
- [PyTorch] Handle reserved keyword arguments in FX codegen ([#199930](https://github.com/pytorch/pytorch/pull/199930))
- [fx] Make _Patcher's already-patched guard actually fire ([#201464](https://github.com/pytorch/pytorch/pull/201464))
- [dynamic shapes] Keep the sign of a constant in _reduce_to_lowest_terms ([#201524](https://github.com/pytorch/pytorch/pull/201524))
- [CPP FakeTensor] Track C++ fakes in non-strict export leak detection ([#200134](https://github.com/pytorch/pytorch/pull/200134))
- deprecate constrain_unify and move legacy symbolic unification into Helion (#202698) ([#202698](https://github.com/pytorch/pytorch/pull/202698))
- Cache symbol replacement results by replacement and range versions ([#203251](https://github.com/pytorch/pytorch/pull/203251))
- Invalidate caches after axiom growth ([#203253](https://github.com/pytorch/pytorch/pull/203253))
- [fx] Fix the race between a trace's wrap patching and module imports on other threads ([#205435](https://github.com/pytorch/pytorch/pull/205435))
- Do not persist evaluate_expr fallback results across ShapeEnv changes (#205425) ([#205425](https://github.com/pytorch/pytorch/pull/205425))
- Fix SymInt.__round__ for negative ndigits ([#199897](https://github.com/pytorch/pytorch/pull/199897))
### not user facing
- [ROCm] Unskip TestVisionTracing torchvision tracing tests ([#200067](https://github.com/pytorch/pytorch/pull/200067))
- [Testcase Refactoring] Add hw_classification in test/test_fx_experimental.py ([#192746](https://github.com/pytorch/pytorch/pull/192746))
- Fix invalid escape warnings in tests ([#200597](https://github.com/pytorch/pytorch/pull/200597))
- [Testcase Refactoring] Add hw_classification in test/fx/test_fx_node_hook.py ([#193248](https://github.com/pytorch/pytorch/pull/193248))
- [Testcase Refactoring] Add hw_classification in test/fx/test_fx_split_node_finder.py ([#193269](https://github.com/pytorch/pytorch/pull/193269))
- [Testcase Refactoring] Add hw_classification in test/fx/test_fx_param_shape_control_flow.py ([#193251](https://github.com/pytorch/pytorch/pull/193251))
- [Testcase Refactoring] Classify fx graph runnable tests by hardware ([#193271](https://github.com/pytorch/pytorch/pull/193271))
- Fix stale symbolic-shape cache results after value ranges are narrowed. ([#202505](https://github.com/pytorch/pytorch/pull/202505))
- [fx] Resolve lazy imports with FX's patches reverted when scanning for autowrap targets ([#202252](https://github.com/pytorch/pytorch/pull/202252))
- [test] Skip test_optimize_for_inference_cpu_torchvision under Dynamo ([#203584](https://github.com/pytorch/pytorch/pull/203584))
- [FX] Ignore incidental cuBLASLt capture checks in profiler snapshot ([#203742](https://github.com/pytorch/pytorch/pull/203742))
- [CPP FakeTensor] Store the item memo on C++ fakes ([#203090](https://github.com/pytorch/pytorch/pull/203090))
- [Testcase Refactoring]  Add hw_classification to inductor test files ([#191722](https://github.com/pytorch/pytorch/pull/191722))
- Do not memoize symbolic mod; key the op memo on resolved operands ([#203252](https://github.com/pytorch/pytorch/pull/203252))
### security
