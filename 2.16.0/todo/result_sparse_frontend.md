
# Release notes worksheet: sparse_frontend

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

## sparse_frontend
### bc breaking
- [sparse] Write CSR out= results through non-contiguous values views ([#203228](https://github.com/pytorch/pytorch/pull/203228))
### deprecation
### new features
### improvements
- [sparse][CUDA] Support batched CSR in bmm/baddbmm ([#199650](https://github.com/pytorch/pytorch/pull/199650))
- Remove unreachable breaks after return/throw/TORCH_CHECK(false) (#202261) ([#202261](https://github.com/pytorch/pytorch/pull/202261))
### bug fixes
### performance
### docs
### devs
### Untopiced
- Key sparse Triton tuning tables by the current accelerator ([#194176](https://github.com/pytorch/pytorch/pull/194176))
- Use const_data_ptr for read-only inputs in CTC loss and semi-structured sparsity ([#199477](https://github.com/pytorch/pytorch/pull/199477))
- Lift keepdim and dtype limitations in norm_sparse ([#192443](https://github.com/pytorch/pytorch/pull/192443))
- [sparse] Added layout validation for self and out in sspaddmm ([#199783](https://github.com/pytorch/pytorch/pull/199783))
- [CUDA][Sparse] addmm: fix incorrect result with CSR/CSC inputs when result changes nnz, or has different sparse pattern compared to that of the matmul ([#202778](https://github.com/pytorch/pytorch/pull/202778))
- Optimize CSR SpMM CPU grain size and inner accumulation ([#188237](https://github.com/pytorch/pytorch/pull/188237))
- [sparse] Avoid division by zero in the sparse intersection coalesce heuristic ([#204266](https://github.com/pytorch/pytorch/pull/204266))
- [sparse] Fix wrong CSR results for strided COO indices (#202122) ([#202883](https://github.com/pytorch/pytorch/pull/202883))
- Make sparse-dense matmul deterministic on CUDA under deterministic mode ([#202968](https://github.com/pytorch/pytorch/pull/202968))
### not user facing
- Use explicit data pointer access in sparse kernels ([#199473](https://github.com/pytorch/pytorch/pull/199473))
### security
