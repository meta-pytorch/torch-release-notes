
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## distributed (fsdp)
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
### performance
### docs
- Note deprecated FSDP1 APIs in their docs, document `StateDictType`, `ShardedGradScaler`, wrap policies and `ParallelStyle`, and fix stale pipelining and DTensor docs ([#200871](https://github.com/pytorch/pytorch/pull/200871))
### devs
### not user facing
- Keep the FSDP2 wrapper class when rebuilding modules from saved guard state, and make `disable_fsdp_module_new_init()` affect only the current context ([#198784](https://github.com/pytorch/pytorch/pull/198784))
- Reuse worker processes for DTensor math and matrix tests and deduplicate an FSDP test grid ([#199791](https://github.com/pytorch/pytorch/pull/199791))
- Fold the private FSDP2 reduce-scatter copy-in op into `chunk_cat_mixed_dtype` ([#200179](https://github.com/pytorch/pytorch/pull/200179))
- Keep FSDP/HSDP/TP tests within the RCCL `/dev/shm` budget on ROCm ([#200632](https://github.com/pytorch/pytorch/pull/200632))
- Run three FSDP test files on Intel GPUs ([#196768](https://github.com/pytorch/pytorch/pull/196768))
### security
