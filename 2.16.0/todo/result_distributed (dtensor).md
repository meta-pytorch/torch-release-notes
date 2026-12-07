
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## distributed (dtensor)
### bc breaking
### deprecation
### new features
### improvements
- Add a `dtype` argument to `torch.nn.utils.get_total_norm` to accumulate the norms in a wider dtype, and fix `torch._foreach_norm(..., dtype=...)` on DTensors ([#194033](https://github.com/pytorch/pytorch/pull/194033))
  <!-- REVIEW: label `release notes: distributed (dtensor)`; the public change is in `torch.nn.utils`, so the owner may prefer nn_frontend -->
- Support batch-sharded (`Shard(0)`) `GroupNorm` backward in DTensor ([#200533](https://github.com/pytorch/pytorch/pull/200533))
### bug fixes
- Fix `copy.deepcopy`, `torch.save` and pickling of wrapper tensor subclasses, such as a DTensor whose local tensor is a view with a nonzero storage offset (for example `DTensor.from_local(base[2:6], ...)`). These raised `Attempted to call copy_() on an invalid python storage.` or `Attempted to access the data pointer on an invalid python storage.`, and pickling through `multiprocessing` could segfault. Empty views of a non-empty storage now keep their storage when saved ([#203963](https://github.com/pytorch/pytorch/pull/203963))
- Fix wrong gradients when compiling DTensor random ops such as dropout inside `torch.utils.checkpoint`: the backward used a different random mask than the forward. The results of these ops are now saved instead of recomputed, and a selective checkpointing policy that forces them to be recomputed raises an error ([#201456](https://github.com/pytorch/pytorch/pull/201456))
- Fix `no sharding strategy registered` errors when backpropagating through sharded `avg_pool2d`, `avg_pool3d`, `adaptive_avg_pool3d`, `max_pool3d`, `adaptive_max_pool2d` and `adaptive_max_pool3d` ([#182526](https://github.com/pytorch/pytorch/pull/182526))
- Fix `AttributeError: '_OpNamespace' 'device_mesh' object has no attribute '_runtime_compute_coordinate_on_dim'` when a fresh process loads a cached compiled DTensor program built with `compile_on_one_rank=True` and `caching_precompile=True`; importing `torch.distributed.tensor` now registers the `device_mesh` custom ops ([#206146](https://github.com/pytorch/pytorch/pull/206146))
- Fix DTensor `torch._scaled_mm` with 2D scales when the input is sharded on the contracting dimension or is `Partial`; the scales are now replicated ([#200368](https://github.com/pytorch/pytorch/pull/200368))
- Fix DTensor `exponential_`, `log_normal_`, `geometric_` and `multinomial` producing the same values on every shard ([#199643](https://github.com/pytorch/pytorch/pull/199643))
- Fix `NotImplementedError: Operator <op> does not have a sharding strategy registered` for DTensor ops whose decomposition contains an assert, which also broke `torch.compile` of `assert tensor.all()` on DTensors ([#200515](https://github.com/pytorch/pytorch/pull/200515))
- Fix sharded fp16/bf16 DTensor vector norms overflowing to `inf`, which made `clip_grad_norm_` zero every gradient; shard norms are now combined in fp32 ([#203915](https://github.com/pytorch/pytorch/pull/203915))
- Fix DTensor sharding rules that gave wrong results when a pending `Partial` input held NaN or infinities (`sign`, `sgn`, `nan_to_num`, `bucketize`, `fmax`/`fmin`, `nansum`/`nanmean`, inf-norms, `maximum`/`minimum`, `clamp_min`/`clamp_max`, `amax`/`amin`/`max`/`min`, `add`/`sub`); these ops now redistribute the input first ([#205431](https://github.com/pytorch/pytorch/pull/205431))
- Fix DTensor reductions treating an empty `dim` list as "reduce nothing" instead of "reduce all dims", which gave wrong results, `IndexError` from `full_tensor()`, and NaN/inf gradients for `amax`/`amin`/`vector_norm(ord=inf)` backward ([#206389](https://github.com/pytorch/pytorch/pull/206389))
### performance
- Reduce `any` and `all` over sharded DTensors locally and then all-reduce the result, instead of all-gathering the whole input first. Output placements and values do not change. This speeds up DTensor initialization that uses `nn.init.trunc_normal_` (for example, TorchTitan DeepSeek-V3 671B CPU-offload init goes from 245 s to 162 s on the first 8 layers) and lowers peak memory during init ([#204895](https://github.com/pytorch/pytorch/pull/204895))
### docs
### devs
### not user facing
- Bind the `_prims_common` contiguity checks to the C++ helpers so there is one implementation ([#199322](https://github.com/pytorch/pytorch/pull/199322))
- Route fake tensor accesses through helpers in preparation for C++ fake tensors ([#200127](https://github.com/pytorch/pytorch/pull/200127))
- Replace the private DTensor helper `compute_local_shape_and_global_offsets` with `compute_local_shape_and_chunks` ([#203180](https://github.com/pytorch/pytorch/pull/203180))
- Remove the binary `aten.max.out`/`aten.min.out` overloads from DTensor's linear reduction table; they are pointwise ops ([#206665](https://github.com/pytorch/pytorch/pull/206665))
### security
