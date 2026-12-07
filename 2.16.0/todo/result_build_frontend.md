
# Release notes worksheet: build_frontend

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

## build_frontend
### bc breaking
### deprecation
### new features
### improvements
- Avoid reporting GCC for Clang builds ([#204479](https://github.com/pytorch/pytorch/pull/204479))
### bug fixes
- [Windows] Drop the torch/lib DLL preload glob ([#202206](https://github.com/pytorch/pytorch/pull/202206))
- [Windows] Preload bundled cuDNN DLLs from torch\lib ([#203663](https://github.com/pytorch/pytorch/pull/203663))
- Work around GCC 16.1 ICE in GridSampler cubic tap resolution ([#204093](https://github.com/pytorch/pytorch/pull/204093))
- [Build] Extend the ARM SVE workaround to GCC 15 before 15.3 ([#203547](https://github.com/pytorch/pytorch/pull/203547))
### performance
### docs
### devs
### Untopiced
- Serialize ninja per build directory instead of splitting it ([#192251](https://github.com/pytorch/pytorch/pull/192251))
### not user facing
- [distributed] Build NCCL EP by default so TokenSwitchNCCL is enabled by default ([#204363](https://github.com/pytorch/pytorch/pull/204363))
### security
