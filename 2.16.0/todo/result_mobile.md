
# Release notes worksheet: mobile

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

## mobile
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Fix `torch.device(type, index)` in TorchScript: it raised `Expected String but got Int` when graph executor optimization was off, and the peephole pass folded a non-constant index to 0, so it returned `cuda:0` for every index ([#200636](https://github.com/pytorch/pytorch/pull/200636))
- Raise `Storage size calculation overflowed` on mobile builds for tensors whose element count or storage size overflows, instead of silently wrapping the size ([#203242](https://github.com/pytorch/pytorch/pull/203242))
- Fix kernel override and deregistration on mobile builds, which now restore the previous kernel as server builds do, and support `OperatorHandle::getTags()` and `hasTag()` there ([#203469](https://github.com/pytorch/pytorch/pull/203469))
- Fix selective (mobile) builds traced before 2.15 failing with `dtype 'Float' not selected for kernel tag cascade_powsum_cpu` in `vector_norm`, a regression in 2.15 ([#205834](https://github.com/pytorch/pytorch/pull/205834))
### performance
### docs
### devs
- Remove the unused `USE_LITE_PROTO`, `BUILD_JNI` and `TRACING_BASED` CMake options ([#205513](https://github.com/pytorch/pytorch/pull/205513))
- Remove the mobile-only CMake options `BUILD_LITE_INTERPRETER`, `BUILD_MOBILE_BENCHMARK`, `BUILD_MOBILE_TEST`, `USE_VULKAN` (with `USE_VULKAN_FP16_INFERENCE` and `USE_VULKAN_RELAXED_PRECISION`), `USE_PYTORCH_METAL`, `USE_PYTORCH_METAL_EXPORT`, `USE_COREML_DELEGATE`, `USE_SOURCE_DEBUG_ON_MOBILE` and `USE_LITE_INTERPRETER_PROFILER` ([#205515](https://github.com/pytorch/pytorch/pull/205515))
### not user facing
### security
- Reject out-of-range operator indices when loading lite interpreter models that need operator upgraders, instead of reading out of bounds ([#202626](https://github.com/pytorch/pytorch/pull/202626))
