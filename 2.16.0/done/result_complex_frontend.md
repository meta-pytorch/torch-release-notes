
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## complex_frontend
### bc breaking
### deprecation
### new features
### improvements
- Extend the experimental, opt-in complex support in `torch.compile` (`torch._functorch.config.enable_complex_wrapper = True`) to `torch.fft` ops, `torch.linalg` ops such as `det`, `qr`, `svdvals` and `eigvals`, `index_put`, `index_copy` and `index_fill`, and more ops including `lerp`, `logsumexp`, `roll`, `tril`, `addcmul` and `vdot`. These previously failed to compile with `Multiple dispatch failed for ...; all __torch_dispatch__ handlers returned NotImplemented` ([#201703](https://github.com/pytorch/pytorch/pull/201703), [#203014](https://github.com/pytorch/pytorch/pull/203014))
### bug fixes
### performance
- Speed up complex code compiled with `torch._functorch.config.enable_complex_wrapper`, such as complex rotary embeddings: Inductor now generates kernels for `view_as_complex`, `torch.complex` and `torch.polar` on real inputs instead of falling back to ATen for them (up to 2.7x faster on a RoPE benchmark) ([#204779](https://github.com/pytorch/pytorch/pull/204779))
### docs
### devs
### not user facing
- Avoid a redundant scalar-to-tensor conversion when assigning a Python scalar to `.real` or `.imag` of a complex tensor ([#188973](https://github.com/pytorch/pytorch/pull/188973))
- Support in-place view ops (`unsqueeze_`, `squeeze_`, `transpose_`, `t_`, `as_strided_`) on the private `ComplexTensor` subclass ([#203007](https://github.com/pytorch/pytorch/pull/203007))
### security
