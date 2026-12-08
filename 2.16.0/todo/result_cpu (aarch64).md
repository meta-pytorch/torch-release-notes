
# Release notes worksheet: cpu (aarch64)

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

## cpu (aarch64)
### bc breaking
### deprecation
### new features
### improvements
- Match x86 AVX2 numerics in NEON `layer_norm` and `group_norm` statistics ([#204869](https://github.com/pytorch/pytorch/pull/204869))
### bug fixes
- Fix bf16/fp16 rounding errors in vectorized FMA (NEON, SVE, some x86 paths) and AArch64 `reciprocal` and `rsqrt`; last bits of results may change ([#204074](https://github.com/pytorch/pytorch/pull/204074), [#203940](https://github.com/pytorch/pytorch/pull/203940))
### performance
- Speed up vectorized `float64` kernels on AArch64 with SVE FMA and NEON `int64` conversions ([#200724](https://github.com/pytorch/pytorch/pull/200724), [#200730](https://github.com/pytorch/pytorch/pull/200730))
### docs
### devs
- Add `VecBool<T>`: on SVE, `Vectorized` comparisons now return an `svbool_t` predicate instead of a mask ([#202420](https://github.com/pytorch/pytorch/pull/202420))
  <!-- REVIEW: Do out-of-tree SVE kernels need a migration note? -->
### not user facing
### security
