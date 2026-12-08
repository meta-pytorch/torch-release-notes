
# Release notes worksheet: caffe2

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

## caffe2
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
### not user facing
- Remove the obsolete arm64 standalone-par packaging workaround for internal codegen binaries ([#200647](https://github.com/pytorch/pytorch/pull/200647))
- Link the AOTInductor ATen C shim into an internal library build ([#201878](https://github.com/pytorch/pytorch/pull/201878))
- Fix `-Wunreachable-code-break` findings across the C++ sources ([#202093](https://github.com/pytorch/pytorch/pull/202093), [#202094](https://github.com/pytorch/pytorch/pull/202094))
- Migrate internal TARGETS files to BUCK ([#203262](https://github.com/pytorch/pytorch/pull/203262), [#203822](https://github.com/pytorch/pytorch/pull/203822), [#204069](https://github.com/pytorch/pytorch/pull/204069), [#204071](https://github.com/pytorch/pytorch/pull/204071), [#204072](https://github.com/pytorch/pytorch/pull/204072))
### security
