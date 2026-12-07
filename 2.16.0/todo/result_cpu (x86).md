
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## cpu (x86)
### bc breaking
### deprecation
### new features
### improvements
- Compute the trailing elements of vectorized CPU elementwise kernels with masked vector loads and stores instead of the scalar fallback, so results no longer depend on an element's position in the tensor; tail elements of binary, pointwise, `pow`, comparison and range-factory kernels may change in the last bits ([#200101](https://github.com/pytorch/pytorch/pull/200101))
  <!-- REVIEW: the PR body is a one-line re-land note; confirm the user-visible effect (numerics consistency vs. performance) and the area. -->
- Upgrade oneDNN to v3.14.1 for CPU (x86 and AArch64) ([#202414](https://github.com/pytorch/pytorch/pull/202414))
### bug fixes
- Fix a buffer overflow in `zero_()` on MKLDNN tensors with bfloat16 or float16 dtype ([#204364](https://github.com/pytorch/pytorch/pull/204364))
- Fix the AVX2/AVX512 fast `exp` used by CPU flash attention: it returned 0 for inputs with subnormal results and for inputs in [-87.34, -86.99), and turned NaN into a finite value ([#197785](https://github.com/pytorch/pytorch/pull/197785))
### performance
### docs
### devs
- Fix `Vectorized<Half>::zero_mask()` and `Vectorized<BFloat16>::zero_mask()` on AVX2 returning two bits per element instead of one ([#202480](https://github.com/pytorch/pytorch/pull/202480))
### not user facing
### security
