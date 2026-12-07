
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## cpu (aarch64)
### bc breaking
### deprecation
### new features
### improvements
- Make the CPU `layer_norm` forward (and the mean and variance computation of `group_norm`) on aarch64 NEON give the same results as on x86 AVX2. On NEON, long rows also get about 10-20% faster, while rows shorter than about 64 elements get slower ([#204869](https://github.com/pytorch/pytorch/pull/204869))
### bug fixes
- Fix `torch.segment_reduce` losing precision for float16 and bfloat16 inputs on CPU and CUDA by accumulating in float; for example, summing 4096 float16 ones returned 2048 ([#204079](https://github.com/pytorch/pytorch/pull/204079))
- Fix vectorized fused multiply-add for float16 and bfloat16 on CPU, which rounded the product before the add on several builds (aarch64 NEON and SVE, x86 without AVX2, and `fmsub`/`fnmadd`/`fnmsub` on AVX2 and AVX-512). This can change the last bit of results of ops such as float16/bfloat16 `torch.add` and `torch.sub` with `alpha` ([#204074](https://github.com/pytorch/pytorch/pull/204074))
- Fix BF16 `reciprocal` and BF16/Half `rsqrt` on AArch64 CPUs being more than 1 ULP off and disagreeing with `1 / x`; both now compute in fp32 and round once, as on x86 AVX2, so some results change by up to about 1 ULP and the SVE128 paths are somewhat slower ([#203940](https://github.com/pytorch/pytorch/pull/203940))
### performance
- Speed up `float64` vectorized CPU kernels on AArch64 with SVE fused multiply-add for `Vectorized<double>` and NEON `double` <-> `int64_t` conversions ([#200724](https://github.com/pytorch/pytorch/pull/200724), [#200730](https://github.com/pytorch/pytorch/pull/200730))
  <!-- REVIEW: neither PR includes benchmark numbers; confirm these merit a performance entry. -->
### docs
### devs
- Add `VecBool<T>` to the CPU `Vectorized` library; on SVE builds, comparisons now return an SVE predicate (`svbool_t`) instead of a `Vectorized<T>` mask, which affects custom kernels that use `Vectorized` comparisons on SVE ([#202420](https://github.com/pytorch/pytorch/pull/202420))
  <!-- REVIEW: Check whether out-of-tree kernels that use `Vectorized` comparisons on SVE need a migration note. -->
### not user facing
### security
