
# Release notes worksheet: distributed (fsdp)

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

## distributed (fsdp)
### bc breaking
### deprecation
### new features
- Add `FSDPModule.set_custom_all_reduce` and the `AllReduce`/`DefaultAllReduce` interfaces to replace FSDP2's HSDP or `replicate()` gradient all-reduce, for example with sharded relay all-reduce on AMD GPUs ([#203312](https://github.com/pytorch/pytorch/pull/203312))
### improvements
- Add `FSDPModule.get_all_gather_copy_in_stream()`, which returns the stream FSDP2 uses for host-to-device parameter copies under `CPUOffloadPolicy`, so code such as activation offloading can order its own copies after FSDP's ([#205180](https://github.com/pytorch/pytorch/pull/205180))
### bug fixes
- Fix an FSDP2 copy-out error (`start (0) + length (N) exceeds dimension size (M)`) during gradient accumulation with an integer `reshard_after_forward` when a group used in forward is not used in backward ([#199729](https://github.com/pytorch/pytorch/pull/199729))
- Fix FSDP2 with an integer `reshard_after_forward` for `Shard(i>0)` parameters, which raised an `IndexError` when all-gathering the post-forward shards in backward; unsupported layouts now raise `NotImplementedError` ([#200985](https://github.com/pytorch/pytorch/pull/200985))
- Fix FSDP2 all-gather extensions on a size-1 shard mesh (for example HSDP with one rank per shard group, or `replicate()`): every payload now reaches `fsdp_post_all_gather`, not only the first, and extensions with zero payloads no longer raise `IndexError` ([#200986](https://github.com/pytorch/pytorch/pull/200986))
- Fix FSDP2 dividing gradients twice for shard groups of size 1 when the divide factor is split into pre/post factors (fp16 reduce dtype or `force_sum_reduction_for_comms`) ([#203693](https://github.com/pytorch/pytorch/pull/203693))
### performance
- Avoid allocating and copying an extra gradient-sized buffer in FSDP2 for shard groups of size 1, lowering peak memory ([#203556](https://github.com/pytorch/pytorch/pull/203556))
- Skip the reduce-scatter buffer and copy-in in FSDP2 on a size-1 shard mesh without all-reduce, lowering peak memory for large expert groups ([#204942](https://github.com/pytorch/pytorch/pull/204942))
- Cast each shard straight into its unsharded parameter when `fully_shard` runs on a size-1 shard mesh with a `param_dtype`, saving one kernel launch and one temporary per parameter ([#204750](https://github.com/pytorch/pytorch/pull/204750))
- Speed up the mixed-dtype gradient copy-in before `fully_shard`'s reduce-scatter by vectorizing the bf16/fp16-to-fp32 cast in the fused `chunk_cat` kernel (up to 3x faster on GB200/GB300, 1.2x on H100) ([#204752](https://github.com/pytorch/pytorch/pull/204752))
### docs
- Fix stale pipelining and DTensor docs, add deprecation notes to deprecated FSDP1 APIs that match their runtime `FutureWarning`s, and document `StateDictType`, `OptimStateKeyType`, `ShardedGradScaler`, `ModuleWrapPolicy`, `CustomPolicy` and `ParallelStyle` ([#200871](https://github.com/pytorch/pytorch/pull/200871))
### devs
- Fix building the FSDP chunk-cat CUDA kernel with AMD clang 18 (ROCm 6.2.1) ([#202130](https://github.com/pytorch/pytorch/pull/202130))
### not user facing
- Keep the FSDP2 wrapper class when rebuilding modules from saved guard state, and make `disable_fsdp_module_new_init()` affect only the current context ([#198784](https://github.com/pytorch/pytorch/pull/198784))
- Reuse worker processes for DTensor math and matrix tests and deduplicate an FSDP test grid ([#199791](https://github.com/pytorch/pytorch/pull/199791))
- Fold the private FSDP2 reduce-scatter copy-in op into `chunk_cat_mixed_dtype` ([#200179](https://github.com/pytorch/pytorch/pull/200179))
- Keep FSDP/HSDP/TP tests within the RCCL `/dev/shm` budget on ROCm ([#200632](https://github.com/pytorch/pytorch/pull/200632))
- Run three FSDP test files on Intel GPUs ([#196768](https://github.com/pytorch/pytorch/pull/196768))
### security
