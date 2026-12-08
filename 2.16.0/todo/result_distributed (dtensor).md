
# Release notes worksheet: distributed (dtensor)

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

## distributed (dtensor)
### bc breaking
### deprecation
### new features
### improvements
- Add a `dtype` argument to `torch.nn.utils.get_total_norm`, and fix `torch._foreach_norm(..., dtype=...)` on DTensors ([#194033](https://github.com/pytorch/pytorch/pull/194033))
- Support `Shard(0)` `GroupNorm` backward ([#200533](https://github.com/pytorch/pytorch/pull/200533))
### bug fixes
- Fix `copy.deepcopy`, `torch.save` and pickling of DTensors whose local tensor is an offset view (`invalid python storage` errors) ([#203963](https://github.com/pytorch/pytorch/pull/203963))
- Fix DTensor random ops: identical values on every shard for `exponential_`, `log_normal_`, `geometric_` and `multinomial`, and wrong gradients when compiled under activation checkpointing ([#199643](https://github.com/pytorch/pytorch/pull/199643), [#201456](https://github.com/pytorch/pytorch/pull/201456))
- Fix missing sharding strategies for pooling backward and for ops whose decomposition asserts ([#182526](https://github.com/pytorch/pytorch/pull/182526), [#200515](https://github.com/pytorch/pytorch/pull/200515))
- Fix wrong results from fp16/bf16 norm overflow (zeroing `clip_grad_norm_` gradients), `Partial` inputs holding NaN or inf, empty-`dim` reductions, and `_scaled_mm` with 2D scales ([#203915](https://github.com/pytorch/pytorch/pull/203915), [#205431](https://github.com/pytorch/pytorch/pull/205431), [#206389](https://github.com/pytorch/pytorch/pull/206389), [#200368](https://github.com/pytorch/pytorch/pull/200368))
- Fix `AttributeError` loading a cached compiled DTensor program built with `compile_on_one_rank` ([#206146](https://github.com/pytorch/pytorch/pull/206146))
### performance
- Reduce `any`/`all` on sharded DTensors locally before all-reducing, speeding up `trunc_normal_` init ([#204895](https://github.com/pytorch/pytorch/pull/204895))
### docs
### devs
### not user facing
- Bind the `_prims_common` contiguity checks to the C++ helpers so there is one implementation ([#199322](https://github.com/pytorch/pytorch/pull/199322))
- Route fake tensor accesses through helpers in preparation for C++ fake tensors ([#200127](https://github.com/pytorch/pytorch/pull/200127))
- Replace the private DTensor helper `compute_local_shape_and_global_offsets` with `compute_local_shape_and_chunks` ([#203180](https://github.com/pytorch/pytorch/pull/203180))
- Remove the binary `aten.max.out`/`aten.min.out` overloads from DTensor's linear reduction table; they are pointwise ops ([#206665](https://github.com/pytorch/pytorch/pull/206665))
### security
