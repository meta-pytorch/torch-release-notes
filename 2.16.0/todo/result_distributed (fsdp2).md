
# Release notes worksheet: distributed (fsdp2)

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

## distributed (fsdp2)
### bc breaking
### deprecation
### new features
- Add an experimental opt-in for native FSDP2 collective copies that speeds up `Shard(1)`/`Shard(2)` parameters: `FSDPModule.set_reduce_scatter_input_fn` and the new `torch.distributed.fsdp.experimental` module (`AllGatherInput`, `all_gather_output_fn_with_native_copy`, `reduce_scatter_input_fn_with_native_copy`) ([#197701](https://github.com/pytorch/pytorch/pull/197701))
- Add `FSDPModule.set_unshard_in_current_stream()`, the public counterpart of `_set_unshard_async_op`. It makes FSDP issue its own all-gathers from the current stream, which avoids inter-stream memory fragmentation; explicit forward prefetching is needed to keep the all-gathers overlapped ([#202343](https://github.com/pytorch/pytorch/pull/202343))
  <!-- REVIEW: release notes: distributed (fsdp2); method checked present in the 2.16.0 RC -->
### improvements
- Register the FSDP2 custom ops (`fsdp::all_gather_copy_in`, `split_with_sizes_copy`, `chunk_cat` and `copy_`) once for all backends instead of for a fixed list of devices, so they now dispatch on backends such as MPS, XLA and PrivateUse1 that previously lacked a kernel ([#201854](https://github.com/pytorch/pytorch/pull/201854))
- Keep an FSDP2 unsharded parameter's `grad_dtype` fixed from forward through backward, so a compiled backward does not upcast low-precision gradients ([#200196](https://github.com/pytorch/pytorch/pull/200196))
- Support uneven sharding on a nonzero dimension (`Shard(i > 0)`) in FSDP2, which previously raised `NotImplementedError: FSDP does not support uneven sharding on dim <i>`; all-gather extensions on such parameters must pad their inputs on short and empty ranks ([#203465](https://github.com/pytorch/pytorch/pull/203465))
### bug fixes
### performance
### docs
### devs
### not user facing
- Add private native FSDP2 all-gather copy-out and reduce-scatter copy-in ops ([#197204](https://github.com/pytorch/pytorch/pull/197204))
- Separate FSDP2 collective copy preparation from execution ([#200034](https://github.com/pytorch/pytorch/pull/200034))
### security
