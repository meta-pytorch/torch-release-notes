
# Release notes worksheet: cpu (x86)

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

## cpu (x86)
### bc breaking
### deprecation
### new features
### improvements
- Compute vectorized CPU kernel tails with masked vector ops, which can change their last bits ([#200101](https://github.com/pytorch/pytorch/pull/200101))
- Upgrade oneDNN to 3.14.1 ([#202414](https://github.com/pytorch/pytorch/pull/202414))
### bug fixes
- Fix overflow in MKLDNN bf16/fp16 `zero_()` and wrong subnormals in CPU flash attention's `exp` ([#204364](https://github.com/pytorch/pytorch/pull/204364), [#197785](https://github.com/pytorch/pytorch/pull/197785))
- Fix wrong results from the first parallel unary op (`sqrt`, `cos`, `exp`, ...) in a process, caused by a race in oneMKL initialization ([#207399](https://github.com/pytorch/pytorch/pull/207399))
### performance
### docs
### devs
- Fix AVX2 `Vectorized<Half/BFloat16>::zero_mask()` ([#202480](https://github.com/pytorch/pytorch/pull/202480))
### not user facing
### security
