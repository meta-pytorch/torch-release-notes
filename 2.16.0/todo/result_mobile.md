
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## mobile
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Fix TorchScript `torch.device(type, index)` raising errors or ignoring the index ([#200636](https://github.com/pytorch/pytorch/pull/200636))
- Fix mobile builds wrapping overflowing storage sizes, mishandling kernel overrides, and failing in `vector_norm` with pre-2.15 selective builds ([#203242](https://github.com/pytorch/pytorch/pull/203242), [#203469](https://github.com/pytorch/pytorch/pull/203469), [#205834](https://github.com/pytorch/pytorch/pull/205834))
### performance
### docs
### devs
- Remove unused and mobile-only CMake options, e.g. `BUILD_LITE_INTERPRETER` and `USE_VULKAN` ([#205513](https://github.com/pytorch/pytorch/pull/205513), [#205515](https://github.com/pytorch/pytorch/pull/205515))
### not user facing
### security
- Bounds-check operator indices when loading lite interpreter models ([#202626](https://github.com/pytorch/pytorch/pull/202626))
