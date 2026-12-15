
# Release notes worksheet: linalg_frontend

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

## linalg_frontend
### bc breaking
- CPU `torch.linalg.vector_norm` with `ord` 0, 1 and 2 now uses cascade summation, which also changes `torch.nansum` and `torch.nanmean` ([#202533](https://github.com/pytorch/pytorch/pull/202533))

  Large norms are more accurate and up to 40x faster, but CPU norms and `nansum` can differ from 2.15 in the last bits and depend on the thread count. A multi-threaded `nansum` over `inf` and `-inf` now returns NaN, as `np.nansum` does. The old order cannot be restored; compare results with a tolerance.

  Version 2.15:
  ```python
  >>> x = torch.ones(2**16); x[0], x[1] = float("inf"), float("-inf")
  >>> torch.nansum(x)  # 4 threads
  tensor(32768.)
  ```

  Version 2.16:
  ```python
  >>> torch.nansum(x)  # 4 threads
  tensor(nan)
  ```
- `torch.linalg.svd` and `torch.linalg.svdvals` now validate `driver=` on every device and for empty inputs, and ignore it with a warning on ROCm ([#198465](https://github.com/pytorch/pytorch/pull/198465))

  Unknown names now raise `unknown svd driver <name>. Expected one of gesvd, gesvdj, or gesvda.`, and empty inputs off cuSOLVER raise ``keyword argument `driver=` is only supported on CUDA inputs with cuSOLVER backend`` too. On ROCm, valid names now warn and keep the `gesvd` fallback. Pass `driver=` only on CUDA with cuSOLVER.

  Version 2.15:
  ```python
  >>> torch.linalg.svd(torch.randn(3, 3), driver="foo")
  RuntimeError: torch.linalg.svd: keyword argument `driver=` is only supported on CUDA inputs with cuSOLVER backend.
  ```

  Version 2.16:
  ```python
  >>> torch.linalg.svd(torch.randn(3, 3), driver="foo")
  RuntimeError: torch.linalg.svd: unknown svd driver foo. Expected one of gesvd, gesvdj, or gesvda.
  ```
- On CUDA, `torch.linalg.lu_factor(..., pivot=False)` and `torch.linalg.ldl_factor(..., hermitian=True)` no longer use MAGMA, even with `torch.backends.cuda.preferred_linalg_library("magma")` ([#195439](https://github.com/pytorch/pytorch/pull/195439), [#201844](https://github.com/pytorch/pytorch/pull/201844), [#201048](https://github.com/pytorch/pytorch/pull/201048))

  This completes the move away from MAGMA that 2.15 started with pivoted LU. It affects only code that sets `torch.backends.cuda.preferred_linalg_library("magma")`: both ops now use faster cuSOLVER or built-in kernels, and `lu_factor` warns `MAGMA, as a linear algebra backend, is deprecated`. Use the default backend.

  Version 2.15:
  ```python
  torch.backends.cuda.preferred_linalg_library("magma")
  torch.linalg.lu_factor(A, pivot=False)  # MAGMA
  ```

  Version 2.16:
  ```python
  torch.backends.cuda.preferred_linalg_library("default")
  torch.linalg.lu_factor(A, pivot=False)  # cuSOLVER
  ```
  <!-- REVIEW: not run (needs CUDA with MAGMA); on ROCm ldl_factor still uses MAGMA and its warning names linalg.eig -->
### deprecation
- The MAGMA dependency will be removed from CUDA builds in 2.17

  PyTorch 2.16 is the last release whose CUDA builds include MAGMA. No CUDA linear algebra op uses it anymore (see the MAGMA entry under Backwards Incompatible Changes), so in the next release (2.17) CUDA builds and wheels will no longer include MAGMA, `torch.cuda.has_magma` will be `False` on them, and the build instructions will no longer ask CUDA source builders to install it. On CUDA, `torch.backends.cuda.preferred_linalg_library("magma")` no longer selects MAGMA in 2.16; use the default backend. ROCm is unaffected: ROCm wheels already ship without MAGMA, and ROCm source builds with MAGMA installed keep using it.
### new features
### improvements
- Add an `out=` variant of `torch._grouped_mm` so exported programs can use out variants ([#205129](https://github.com/pytorch/pytorch/pull/205129))
- Support `torch._weight_int4pack_mm` on ROCm RDNA3, RDNA4 and gfx1250, and speed it up on CDNA ([#201248](https://github.com/pytorch/pytorch/pull/201248))
### bug fixes
- Fix wrong forward-mode AD for `householder_product`, `triangular_solve` and `cholesky_solve`, and limit `cholesky_solve` derivatives to the triangle it reads ([#199656](https://github.com/pytorch/pytorch/pull/199656), [#198602](https://github.com/pytorch/pytorch/pull/198602), [#202468](https://github.com/pytorch/pytorch/pull/202468))
- Fix `torch.linalg.lstsq` on empty inputs, including `gelsd`/`gelss` segfaults, and on CUDA when `A`'s batch broadcasts ([#199696](https://github.com/pytorch/pytorch/pull/199696), [#203043](https://github.com/pytorch/pytorch/pull/203043))
- Fix wrong CUDA results from batched `solve_triangular` with very wide `B`, and `eig` overwriting column-major inputs ([#187717](https://github.com/pytorch/pytorch/pull/187717), [#206233](https://github.com/pytorch/pytorch/pull/206233))
- Fix batched `inv`, `solve`, `qr`, `cholesky` and related ops failing with over 65535 matrices ([#192612](https://github.com/pytorch/pytorch/pull/192612))
- Fix inaccurate small singular values from `svd` and memory errors in batched `eigh` on ROCm ([#199396](https://github.com/pytorch/pytorch/pull/199396), [#199196](https://github.com/pytorch/pytorch/pull/199196))
- Fix `torch.geqrf(..., out=...)` restriding empty `out` tensors of the right shape ([#206909](https://github.com/pytorch/pytorch/pull/206909))
- Fix TunableOp reusing GEMM solutions tuned for another epilogue or bias layout, and holding its results file open ([#204036](https://github.com/pytorch/pytorch/pull/204036), [#202380](https://github.com/pytorch/pytorch/pull/202380), [#203516](https://github.com/pytorch/pytorch/pull/203516))
### performance
- Speed up CUDA `torch.linalg.lu_factor` for unpivoted and rectangular batches, and fix all-NaN columns ([#193404](https://github.com/pytorch/pytorch/pull/193404), [#204630](https://github.com/pytorch/pytorch/pull/204630))
- Use oneDNN for `torch._int_mm` on AArch64 CPUs with SVE and I8MM, up to 70x faster ([#200389](https://github.com/pytorch/pytorch/pull/200389))
### docs
- Fix section headers in the `torch.svd_lowrank` and `torch.pca_lowrank` docs ([#204538](https://github.com/pytorch/pytorch/pull/204538))
### devs
### not user facing
- Split linalg tests into CUDA-only, CPU-only and shared device test classes ([#197243](https://github.com/pytorch/pytorch/pull/197243), [#197244](https://github.com/pytorch/pytorch/pull/197244), [#197245](https://github.com/pytorch/pytorch/pull/197245))
- Unskip vector norm CPU tests on AArch64 ([#202237](https://github.com/pytorch/pytorch/pull/202237))
- Relax MI200 fp16 `grouped_mm` gradient tolerance in tests ([#203673](https://github.com/pytorch/pytorch/pull/203673))
- Add operator benchmarks for grouped GEMM ([#202666](https://github.com/pytorch/pytorch/pull/202666))
- Reuse cuSOLVER workspaces across batched QR loops ([#204826](https://github.com/pytorch/pytorch/pull/204826))
- Clean up dead CUDA 11 test version gates ([#197779](https://github.com/pytorch/pytorch/pull/197779))
- Enable `TestOptimRenewed` on XPU ([#204387](https://github.com/pytorch/pytorch/pull/204387))
### security
