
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
- Sparse compressed `out=` and in-place results with non-contiguous `values()` are now written through the view, and raise when the result has a different nnz ([#203228](https://github.com/pytorch/pytorch/pull/203228))

  This applies to sparse compressed (CSR, CSC, BSR and BSC) tensors whose `values()` is a non-contiguous view.

  `torch.add`, `torch.mm`, `torch.addmm` and `torch.sparse.sampled_addmm` with such an `out=`, and `Tensor.add_`, now write the result through the view on CPU and CUDA. Before, the result was wrong and the storage between the view's elements was overwritten.

  When the result has a different nnz, these ops, as well as `torch.mul` with `out=` and `Tensor.mul_`, now raise a `RuntimeError` instead of restriding the view. The exception is a result with nnz 0: then the values shrink to zero elements, as with `Tensor.zero_()`. `Tensor.resize_as_sparse_`, and `Tensor.resize_` / `Tensor.resize_as_` on a sparse compressed tensor, raise the same error when the values change to another non-empty shape. For BSR, BSC and hybrid CSR/CSC (`dense_dim > 0`) tensors with non-contiguous values, `Tensor.resize_` almost always raises.

  To get the previous result, call the op without `out=`, or pass an `out=` whose values are contiguous, for example `torch.sparse_csr_tensor(out.crow_indices(), out.col_indices(), out.values().contiguous(), out.shape)`. `out.clone()` is not enough for BSR and BSC tensors with transposed blocks, because the clone keeps their non-contiguous strides.

  Version 2.15:
  ```python
  >>> a = torch.tensor([[1., 2.], [3., 4.]]).to_sparse_csr()
  >>> values = torch.zeros(4)[::2]  # non-contiguous view
  >>> out = torch.sparse_csr_tensor(torch.tensor([0, 1, 2]), torch.tensor([0, 1]), values, (2, 2))
  >>> torch.mul(a, a, out=out)  # the result has nnz 4, out has nnz 2
  tensor(crow_indices=tensor([0, 2, 4]),
         col_indices=tensor([0, 1, 0, 1]),
         values=tensor([ 1.,  4.,  9., 16.]), size=(2, 2), nnz=4,
         layout=torch.sparse_csr)
  >>> out.values().is_contiguous()  # the view was restrided
  True
  ```

  Version 2.16:
  ```python
  >>> torch.mul(a, a, out=out)
  RuntimeError: resizing the non-contiguous values of a sparse compressed tensor from size [2] to [4] is not supported: the values must be contiguous or already have the same shape as the result. This usually means that out= (or self of an in-place op) has non-contiguous values and a different nnz than the result
  ```
- Sparse-dense matrix products now honor `torch.use_deterministic_algorithms(True)`: CUDA switches to deterministic cuSPARSE algorithms, and ROCm raises ([#202968](https://github.com/pytorch/pytorch/pull/202968))

  This only changes deterministic mode; the default mode is unchanged.

  On CUDA, `torch.mm`, `torch.addmm`, `torch.sparse.mm`, `torch.sparse.addmm` and `torch.matmul` with a sparse COO, CSR or CSC operand, `torch.mv` (COO, CSR, CSC), `torch.addmv` (CSR, CSC), `torch.bmm` and `torch.baddbmm` with a batched CSR tensor, and `torch.hspmm` now use deterministic cuSPARSE algorithms. They can be slower: on a matrix with one very dense row, `mm` took 5.8× as long with COO and 17.9× with CSR.

  On ROCm, the same calls, except `torch.bmm` with a sparse COO tensor, now raise the nondeterministic-algorithm error, or warn with `warn_only=True`. This includes the backward of `torch.sparse.mm`. hipSPARSE documents no deterministic SpMM algorithm. Before, they ran without an error. To run them anyway, pass `warn_only=True` to `torch.use_deterministic_algorithms`, or turn deterministic mode off around the call.

  Version 2.15 (ROCm):
  ```python
  >>> torch.use_deterministic_algorithms(True)
  >>> torch.mm(sparse_csr, dense)  # runs, with a nondeterministic algorithm
  ```

  Version 2.16 (ROCm):
  ```python
  >>> torch.use_deterministic_algorithms(True)
  >>> torch.mm(sparse_csr, dense)
  RuntimeError: addmm_out_sparse_compressed_cuda does not have a deterministic implementation, but you set 'torch.use_deterministic_algorithms(True)'. You can turn off determinism just for this operation, or you can use the 'warn_only=True' option, if that's acceptable for your application. You can also file an issue at https://github.com/pytorch/pytorch/issues to help us prioritize adding deterministic support for this operation.
  ```
### deprecation
### new features
### improvements
- Support `keepdim=True` in full-reduction norms of sparse COO tensors (`torch.linalg.vector_norm`, `torch.norm` and `Tensor.norm`), and `dtype` in `torch.linalg.vector_norm` and in `torch.norm` and `Tensor.norm` with a numeric `p`, which raised before ([#192443](https://github.com/pytorch/pytorch/pull/192443))
### bug fixes
- Fix silently wrong results from `torch.addmm` with sparse compressed tensors: on CUDA with a sparse CSR `input` and sparse CSR or CSC `mat1` and `mat2` when `beta != 0` and the sparsity pattern of `input` differs from that of `mat1 @ mat2`, and on CPU and CUDA with sparse CSC `input`, `mat1` and `mat2` when the result has a different nnz than `input` ([#202778](https://github.com/pytorch/pytorch/pull/202778))
- Fix wrong values when converting a sparse COO tensor with non-contiguous indices, such as one built from a transposed `(nnz, 2)` coordinate list, to CSR or BSR ([#202883](https://github.com/pytorch/pytorch/pull/202883))
- Fix `INTERNAL ASSERT FAILED` from `torch.bmm` and `torch.baddbmm` with batched sparse CSR inputs on CUDA, which now return the product, and from `torch.sspaddmm` with a non-sparse `self` or `out`, which now raises a clear error ([#199650](https://github.com/pytorch/pytorch/pull/199650), [#199783](https://github.com/pytorch/pytorch/pull/199783))
- Fix a crash (SIGFPE on x86) in sparse COO `mul` when a sparse dimension has size 0, or when the product of the sparse sizes is a multiple of 2^32, such as 65536 × 65536 ([#204266](https://github.com/pytorch/pytorch/pull/204266))
### performance
- Speed up sparse CSR and CSC matrix products with dense matrices on CPU builds without MKL, such as Linux aarch64 and macOS ([#188237](https://github.com/pytorch/pytorch/pull/188237))
### docs
### devs
### not user facing
- Look up tuned Triton kernel parameters in the private `torch.sparse._triton_ops_meta` tables by the input tensor's device, with no change on CUDA or XPU ([#194176](https://github.com/pytorch/pytorch/pull/194176))
- Use `const_data_ptr` and `mutable_data_ptr` for explicit data pointer access in sparse kernels, CTC loss and semi-structured sparsity ([#199473](https://github.com/pytorch/pytorch/pull/199473), [#199477](https://github.com/pytorch/pytorch/pull/199477))
- Remove unreachable `break`s after `return`, `throw` and `TORCH_CHECK(false)` ([#202261](https://github.com/pytorch/pytorch/pull/202261))
### security
