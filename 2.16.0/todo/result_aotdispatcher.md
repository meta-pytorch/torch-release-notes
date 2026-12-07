
# Release notes worksheet: aotdispatcher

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

## aotdispatcher
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Fix `torch.cond` accepting a branch output that aliases an input when the branch also mutates an operand; this now raises the same aliasing error as when the branch does not mutate ([#201809](https://github.com/pytorch/pytorch/pull/201809))
- Fix AOTAutograd partitioner failures under `torch.compiler.config.compile_on_one_rank=True`: with an activation memory budget below 1, runtime estimation failed with `Expected a value of type 'Optional[Device]' for argument 'device' but instead found type 'Node'`, and with selective activation checkpointing whose MUST_SAVE region holds the first `device=` operand, partitioning failed with `AOT Autograd failed to partition the joint forward-backward graph` ([#200822](https://github.com/pytorch/pytorch/pull/200822), [#201245](https://github.com/pytorch/pytorch/pull/201245))
- Fix tracing the joint of a `torch.compiler.nested_compile_region` (`invoke_subgraph`) subgraph produced by `make_fx` or `torch.export`, which failed with `outs_to_grad length (N) != tangents length (M)` ([#192841](https://github.com/pytorch/pytorch/pull/192841))
  <!-- REVIEW: crash in AOTAutograd joint tracing of invoke_subgraph; 2.15 placed nested_compile_region fixes under Inductor and Dynamo, so the owner may prefer one of those -->
- Fix the AOTAutograd cache never hitting for graphs that hold an `invoke_subgraph` call inside another subgraph: loading the entry failed with `AssertionError: invoke_subgraph operands must be a list of tensors/ints/SymInts/Generator, got (Proxy(...), ...)` and it was saved again on every run ([#192842](https://github.com/pytorch/pytorch/pull/192842))
- Fix training graphs compiled with inlined saved tensors hooks packing every saved tensor twice when loaded from a saved artifact (precompile, a `CompilePackage`, or `torch.compiler.load_compiled_function`); the runtime wrapper now follows the compile-time decision to disable the eager hooks ([#200551](https://github.com/pytorch/pytorch/pull/200551))
- Fix `torch.compile` training graphs that contain effectful ops (such as logging) crashing with `CUDA error: misaligned address`, caused by static-input marks not being shifted past effect tokens ([#201731](https://github.com/pytorch/pytorch/pull/201731))
- Fix `torch.compile` failing on activation-checkpointed code whose arithmetic simplifies away (for example an identity such as `x * 1.0` inside the checkpointed function), with errors such as `Node getitem_183 was invalid, but is output`, by never marking graph inputs for recomputation in the min-cut partitioner ([#199629](https://github.com/pytorch/pytorch/pull/199629))
### performance
- Reduce the runtime overhead of compiled functions whose inputs require grad by moving an expensive context manager and a config check off the hot path ([#199186](https://github.com/pytorch/pytorch/pull/199186))
- Reduce warm-cache overhead of compiled functions whose inputs require grad by generating `save_from_forward` code with compile-time values baked in ([#199187](https://github.com/pytorch/pytorch/pull/199187))
- Skip work that warm-cache compiled calls rarely need, saving 1 to 3 us per call ([#199408](https://github.com/pytorch/pytorch/pull/199408))
### docs
### devs
### not user facing
### security
