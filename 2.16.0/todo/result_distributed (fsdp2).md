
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## distributed (fsdp2)
### bc breaking
### deprecation
### new features
- Add `FSDPModule.set_custom_all_reduce()` to replace the HSDP or `replicate()` gradient all-reduce ([#203312](https://github.com/pytorch/pytorch/pull/203312))
- Add `FSDPModule.set_unshard_in_current_stream()` to issue all-gathers on the current stream ([#202343](https://github.com/pytorch/pytorch/pull/202343))
- Add experimental native collective copies for faster `Shard(1)`/`Shard(2)` parameters via `torch.distributed.fsdp.experimental` ([#197701](https://github.com/pytorch/pytorch/pull/197701))
### improvements
- Support uneven `Shard(i > 0)` parameters ([#203465](https://github.com/pytorch/pytorch/pull/203465))
- Add `FSDPModule.get_all_gather_copy_in_stream()` to order copies after CPU-offload transfers ([#205180](https://github.com/pytorch/pytorch/pull/205180))
- Register FSDP2 custom ops for all backends, such as MPS and PrivateUse1 ([#201854](https://github.com/pytorch/pytorch/pull/201854))
- Keep `grad_dtype` fixed so a compiled backward does not upcast low-precision gradients ([#200196](https://github.com/pytorch/pytorch/pull/200196))
### bug fixes
- Fix integer `reshard_after_forward` failing with groups unused in backward or `Shard(i > 0)` parameters ([#199729](https://github.com/pytorch/pytorch/pull/199729), [#200985](https://github.com/pytorch/pytorch/pull/200985))
- Fix size-1 shard groups dropping all-gather extension payloads and dividing gradients twice ([#200986](https://github.com/pytorch/pytorch/pull/200986), [#203693](https://github.com/pytorch/pytorch/pull/203693))
### performance
- Cut memory and copies on size-1 shard meshes, and speed up the mixed-dtype gradient copy-in up to 3x ([#203556](https://github.com/pytorch/pytorch/pull/203556), [#204942](https://github.com/pytorch/pytorch/pull/204942), [#204750](https://github.com/pytorch/pytorch/pull/204750), [#204752](https://github.com/pytorch/pytorch/pull/204752))
### docs
### devs
- Fix building the chunk-cat CUDA kernel with ROCm 6.2.1's clang ([#202130](https://github.com/pytorch/pytorch/pull/202130))
### not user facing
- Add private native FSDP2 all-gather copy-out and reduce-scatter copy-in ops ([#197204](https://github.com/pytorch/pytorch/pull/197204))
- Separate FSDP2 collective copy preparation from execution ([#200034](https://github.com/pytorch/pytorch/pull/200034))
### security
