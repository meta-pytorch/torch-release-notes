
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
- Sparse compressed `out=` results are now written through non-contiguous `values()` views, and a result with a different nnz raises instead of restriding the view ([#203228](https://github.com/pytorch/pytorch/pull/203228))

  This affects sparse compressed tensors (CSR, CSC, BSR, BSC) whose `values()` is a non-contiguous view. `torch.add`, `torch.mm`, `torch.addmm` and `torch.sparse.sampled_addmm` with such an `out=`, and `Tensor.add_`, now write the result through the view on CPU and CUDA. Previously the result was written contiguously into the view's storage, so `out` held wrong values and the storage between the view's elements was overwritten.

  When the result has a different nnz than `out`, these ops, `torch.mul` with `out=` and `Tensor.mul_` now raise a `RuntimeError` instead of silently replacing the view with a contiguous one. A result with nnz 0 still works: the values shrink to zero elements, as with `Tensor.zero_()`. `Tensor.resize_as_sparse_`, and `Tensor.resize_` / `Tensor.resize_as_` on a sparse compressed tensor, raise the same error when the values change to another non-empty shape. For BSR, BSC and hybrid CSR/CSC tensors (`dense_dim > 0`) with non-contiguous values, `Tensor.resize_` almost always raises. To keep the old behavior, pass an `out=` tensor with contiguous values, for example `out = out.clone()` or one built from `values.contiguous()`.

  Version 2.15:
  ```python
  >>> crow, col = torch.tensor([0, 1, 2]), torch.tensor([0, 1])
  >>> a = torch.sparse_csr_tensor(crow, col, torch.tensor([1., 2.]), size=(2, 2))
  >>> b = torch.sparse_csr_tensor(crow, col, torch.tensor([10., 20.]), size=(2, 2))
  >>> buf = torch.full((4,), -99.)
  >>> out = torch.sparse_csr_tensor(crow.clone(), col.clone(), buf[::2], size=(2, 2))
  >>> torch.add(a, b, out=out).to_dense()
  tensor([[ 11.,   0.],
          [  0., -99.]])
  >>> buf
  tensor([ 11.,  22., -99., -99.])
  ```

  Version 2.16:
  ```python
  >>> torch.add(a, b, out=out).to_dense()
  tensor([[11.,  0.],
          [ 0., 22.]])
  >>> buf
  tensor([ 11., -99.,  22., -99.])
  >>> c = torch.sparse_csr_tensor(crow, torch.tensor([1, 0]), torch.tensor([5., 5.]), size=(2, 2))
  >>> out = torch.sparse_csr_tensor(crow.clone(), col.clone(), torch.full((4,), -99.)[::2], size=(2, 2))
  >>> torch.add(a, c, out=out)  # the result has nnz 4, out has nnz 2
  RuntimeError: resizing the non-contiguous values of a sparse compressed tensor from size [2] to [4] is not supported: the values must be contiguous or already have the same shape as the result. This usually means that out= (or self of an in-place op) has non-contiguous values and a different nnz than the result
  ```
  In 2.15 the last call succeeded and replaced `out`'s values with a new contiguous tensor.

- Sparse-dense matrix products now honor `torch.use_deterministic_algorithms(True)` on CUDA and raise the nondeterministic-algorithm error on ROCm ([#202968](https://github.com/pytorch/pytorch/pull/202968))

  With deterministic mode on, `torch.mm`, `torch.addmm`, `torch.sparse.mm`, `torch.sparse.addmm` and `torch.matmul` with a sparse COO, CSR or CSC operand, `torch.mv` (COO, CSR, CSC), `torch.addmv` (CSR, CSC), `torch.bmm` and `torch.baddbmm` with a batched CSR tensor, and `torch.hspmm` now use deterministic cuSPARSE algorithms on CUDA. They can be much slower: on a matrix with one very dense row, `mm` took 5.8x as long with COO and 17.9x with CSR. On ROCm, hipSPARSE has no deterministic SpMM algorithm, so the same calls (except `torch.bmm` with a sparse COO tensor), including the backward of `torch.sparse.mm`, now raise a `RuntimeError` such as `addmm_out_sparse_compressed_cuda does not have a deterministic implementation, but you set 'torch.use_deterministic_algorithms(True)'`. Previously they ran without an error. Default (nondeterministic) mode is unchanged. To run these ops on ROCm in deterministic mode, use `torch.use_deterministic_algorithms(True, warn_only=True)`, which warns instead of raising.

  Version 2.15 (ROCm):
  ```python
  >>> torch.use_deterministic_algorithms(True)
  >>> a = torch.eye(3, device="cuda").to_sparse_csr()
  >>> torch.mm(a, torch.ones(3, 2, device="cuda"))  # runs, nondeterministic
  tensor([[1., 1.],
          [1., 1.],
          [1., 1.]], device='cuda:0')
  ```

  Version 2.16 (ROCm):
  ```python
  >>> torch.mm(a, torch.ones(3, 2, device="cuda"))
  RuntimeError: addmm_out_sparse_compressed_cuda does not have a deterministic implementation, but you set 'torch.use_deterministic_algorithms(True)'. ...
  ```
  <!-- REVIEW: needs a ROCm GPU; the example and the exact error text (op name and full message) were not run, and placement in bc breaking rather than bug fixes is a judgment call. -->
### deprecation
### new features
### improvements
- Support `keepdim=True` and the `dtype` argument in `torch.norm` on sparse COO tensors; both previously raised a `RuntimeError` ([#192443](https://github.com/pytorch/pytorch/pull/192443))
- Look up and store tuned Triton kernel parameters for sparse BSR ops (such as `bsr_dense_addmm`) by the device of the input tensor, so accelerators other than CUDA and XPU can use tuned parameters ([#194176](https://github.com/pytorch/pytorch/pull/194176))
### bug fixes
- Fix `torch.bmm` and `torch.baddbmm` with a batched CSR tensor on CUDA, which raised an internal assertion ([#199650](https://github.com/pytorch/pytorch/pull/199650))
- Raise a clear error in `torch.sspaddmm` when `self` or `out` is not a sparse 2D tensor, instead of an internal assertion ([#199783](https://github.com/pytorch/pytorch/pull/199783))
- Fix incorrect results from `torch.addmm` with CSR or CSC inputs when the result's nnz or sparsity pattern differs from that of the matrix product, on CUDA and CPU ([#202778](https://github.com/pytorch/pytorch/pull/202778))
- Fix a crash (SIGFPE) and a 32-bit overflow in sparse COO intersection ops such as `mul` when a sparse dimension has size zero or the sparse sizes are very large ([#204266](https://github.com/pytorch/pytorch/pull/204266))
- Fix wrong results and out-of-bounds reads when converting a coalesced COO tensor with strided indices (for example a transposed coordinate list) to CSR or BSR, and in sparse matrix products on such tensors ([#202883](https://github.com/pytorch/pytorch/pull/202883))
### performance
- Speed up CSR sparse-dense matrix multiplication on CPU through better row partitioning and an inlined inner accumulation loop ([#188237](https://github.com/pytorch/pytorch/pull/188237))
### docs
### devs
### Untopiced
### not user facing
- Use `const_data_ptr` and `mutable_data_ptr` for explicit data pointer access in sparse kernels, CTC loss and semi-structured sparsity ([#199473](https://github.com/pytorch/pytorch/pull/199473), [#199477](https://github.com/pytorch/pytorch/pull/199477))
- Remove unreachable `break`s after `return`, `throw` and `TORCH_CHECK(false)` ([#202261](https://github.com/pytorch/pytorch/pull/202261))
### security
