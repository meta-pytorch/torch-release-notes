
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## sparse_frontend
### bc breaking
- Sparse compressed `out=` tensors with non-contiguous `values()` are now written through the view, and a result with a different nnz raises ([#203228](https://github.com/pytorch/pytorch/pull/203228))

  This affects CSR, CSC, BSR and BSC `out=` in `torch.add`, `mm`, `addmm`, `mul` and `torch.sparse.sampled_addmm`, plus `add_`, `mul_` and `resize_`. Before, they wrote wrong values or replaced the view. To migrate, pass an `out=` with contiguous values, e.g. `out.clone()`.

  Version 2.15:
  ```python
  >>> torch.add(a, c, out=out)  # out.values() non-contiguous, nnz differs
  # succeeds and replaces out's values
  ```

  Version 2.16:
  ```python
  >>> torch.add(a, c, out=out)
  RuntimeError: resizing the non-contiguous values of a sparse compressed tensor from size [2] to [4] is not supported: ...
  ```
- Sparse-dense matrix products now honor `torch.use_deterministic_algorithms(True)`: CUDA uses slower deterministic cuSPARSE algorithms and ROCm raises ([#202968](https://github.com/pytorch/pytorch/pull/202968))

  This covers `mm`, `addmm`, `matmul`, `mv`, `addmv`, `bmm`, `baddbmm`, `hspmm` and `torch.sparse.mm` with COO, CSR or CSC operands. ROCm has no deterministic SpMM, so it raises `... does not have a deterministic implementation`. Pass `warn_only=True` to warn instead.

  Version 2.15 (ROCm):
  ```python
  >>> torch.mm(sparse_csr, dense)  # deterministic mode on: runs
  ```

  Version 2.16 (ROCm):
  ```python
  >>> torch.mm(sparse_csr, dense)
  RuntimeError: addmm_out_sparse_compressed_cuda does not have a deterministic implementation, ...
  ```
  <!-- REVIEW: not run; needs ROCm -->
### deprecation
### new features
### improvements
- Support `keepdim=True` and `dtype` in `torch.norm` on sparse COO tensors ([#192443](https://github.com/pytorch/pytorch/pull/192443))
- Key tuned Triton BSR kernel parameters by the input's device, for non-CUDA accelerators ([#194176](https://github.com/pytorch/pytorch/pull/194176))
### bug fixes
- Fix wrong results from CSR/CSC `torch.addmm` and from COO-to-CSR/BSR conversion of strided indices ([#202778](https://github.com/pytorch/pytorch/pull/202778), [#202883](https://github.com/pytorch/pytorch/pull/202883))
- Fix crashes in CUDA batched CSR `bmm`/`baddbmm`, `sspaddmm` with non-sparse inputs, and COO `mul` with zero-size dims ([#199650](https://github.com/pytorch/pytorch/pull/199650), [#199783](https://github.com/pytorch/pytorch/pull/199783), [#204266](https://github.com/pytorch/pytorch/pull/204266))
### performance
- Speed up CSR sparse-dense matmul on CPU ([#188237](https://github.com/pytorch/pytorch/pull/188237))
### docs
### devs
### not user facing
- Use `const_data_ptr` and `mutable_data_ptr` for explicit data pointer access in sparse kernels, CTC loss and semi-structured sparsity ([#199473](https://github.com/pytorch/pytorch/pull/199473), [#199477](https://github.com/pytorch/pytorch/pull/199477))
- Remove unreachable `break`s after `return`, `throw` and `TORCH_CHECK(false)` ([#202261](https://github.com/pytorch/pytorch/pull/202261))
### security
