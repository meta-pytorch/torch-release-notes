
# Release notes worksheet: complex_frontend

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

## complex_frontend
### bc breaking
### deprecation
### new features
### improvements
- Expand the experimental support for complex tensors in `torch.compile` (enabled with `torch._functorch.config.enable_complex_wrapper=True`): support the in-place view ops `unsqueeze_`, `squeeze_`, `transpose_`, `t_` and `as_strided_`; run FFT and linear algebra ops, including their `out=` variants, on their native complex kernels; add `index_put` and `prims.rev`; and fall back to the decompositions of a tested set of ops, including `index_copy`, `index_fill` and `norm`, which were never applied before ([#203014](https://github.com/pytorch/pytorch/pull/203014), [#203007](https://github.com/pytorch/pytorch/pull/203007), [#201703](https://github.com/pytorch/pytorch/pull/201703))
### bug fixes
- Fix `view_as_complex`, `complex` and `polar` with real inputs bypassing `ComplexTensor` decomposition under `WrapComplexMode` ([#204779](https://github.com/pytorch/pytorch/pull/204779))
### performance
- Speed up assigning a scalar to `.real`/`.imag` of a complex tensor by avoiding a redundant scalar-to-tensor conversion ([#188973](https://github.com/pytorch/pytorch/pull/188973))
### docs
### devs
### not user facing
### security
