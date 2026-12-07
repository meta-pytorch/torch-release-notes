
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## linalg_frontend
### bc breaking
- `torch.linalg.svd` and `torch.linalg.svdvals` now validate `driver=` on every device and for empty inputs, and ignore it with a warning on ROCm ([#198465](https://github.com/pytorch/pytorch/pull/198465))

  This affects `driver=` in `torch.linalg.svd` and `torch.linalg.svdvals`, including their `out=` forms:
  - Invalid driver names now raise on every device (including CPU, MPS, out-of-tree backends, and the Meta and FakeTensor paths), for empty and non-empty inputs, with the new message `torch.linalg.svd: unknown svd driver <name>. Expected one of gesvd, gesvdj, or gesvda.` Before, non-empty inputs raised the backend's message (``keyword argument `driver=` is only supported on CUDA inputs with cuSOLVER backend`` off cuSOLVER, `unknown svd driver <name> in svd_cusolver computation` on NVIDIA cuSOLVER), non-empty ROCm inputs silently accepted any name, and empty inputs raised nothing.
  - Valid names on inputs that do not use cuSOLVER/hipSOLVER (CPU, MPS, or MAGMA as the preferred backend) now raise the existing ``torch.linalg.svd: keyword argument `driver=` is only supported on CUDA inputs with cuSOLVER backend.`` error on empty inputs too. Before, only non-empty inputs raised.
  - On ROCm, valid names are ignored with a once-per-process `UserWarning` (``torch.linalg.svd: the `driver` argument is ignored on ROCm; the default algorithm and fallback behavior are unchanged.``), and the default `gesvdj` path keeps its `gesvd` fallback. Before, they were silently ignored and disabled that fallback.

  To migrate, pass `driver=None` (the default) or one of `gesvd`, `gesvdj`, `gesvda`, and only on CUDA inputs that use cuSOLVER. On ROCm, omit `driver=` to avoid the warning.

  Version 2.15:
  ```python
  >>> torch.linalg.svd(torch.randn(3, 3), driver="foo")
  RuntimeError: torch.linalg.svd: keyword argument `driver=` is only supported on CUDA inputs with cuSOLVER backend.
  >>> torch.linalg.svd(torch.empty(0, 3), driver="gesvd")  # no error
  ```

  Version 2.16:
  ```python
  >>> torch.linalg.svd(torch.randn(3, 3), driver="foo")
  RuntimeError: torch.linalg.svd: unknown svd driver foo. Expected one of gesvd, gesvdj, or gesvda.
  >>> torch.linalg.svd(torch.empty(0, 3), driver="gesvd")
  RuntimeError: torch.linalg.svd: keyword argument `driver=` is only supported on CUDA inputs with cuSOLVER backend.
  ```
  <!-- REVIEW: the CPU examples were run on 2.15.0 and the 2.16 RC; the ROCm warning text comes from the merged diff and was not run on ROCm hardware. -->
- CPU `torch.linalg.vector_norm` with `ord` 0, 1 and 2 now uses cascade summation, which changes `torch.nansum` and `torch.nanmean` results in edge cases ([#202533](https://github.com/pytorch/pytorch/pull/202533))

  For real floating-point CPU inputs, `vector_norm` with `ord` 0, 1 and 2 now uses the same cascade summation as `torch.sum`. Large norms are much more accurate (for example, `vector_norm(torch.ones(10**4, 10**4), 1)` no longer saturates) and up to 40x faster. The change brings these differences, all on CPU and only in the last bits or in special values:
  - A multi-threaded `nansum` used to return a finite result when `inf` and `-inf` fell into the same thread's chunk, while a single thread returned NaN. It now returns NaN at any thread count, as `np.nansum` does.
  - A multi-threaded `nansum` to one element now adds the per-thread partial sums one after another, so its last bits can differ from 2.15 for finite inputs too.
  - `nanmean` is built on `nansum`, so both points above apply to it as well.
  - More norms (`ord=2` with `dim=None` on contiguous inputs, multi-output norms, and norms of strided inputs) now depend on the thread count in the last bits, as contiguous `ord` 0 and 1 norms already did.

  Other `ord` values, complex inputs and CUDA are unchanged. There is no way to restore the old summation order. Code that compares CPU norms or `nansum` results bit for bit across releases or thread counts should use a tolerance.

  Version 2.15:
  ```python
  >>> torch.set_num_threads(4)
  >>> x = torch.ones(2**16); x[0] = float("inf"); x[1] = float("-inf")
  >>> torch.nansum(x), torch.nanmean(x)
  (tensor(32768.), tensor(0.5000))
  >>> torch.linalg.vector_norm(torch.ones(10**4, 10**4), 1)
  tensor(67108864.)
  ```

  Version 2.16:
  ```python
  >>> torch.set_num_threads(4)
  >>> x = torch.ones(2**16); x[0] = float("inf"); x[1] = float("-inf")
  >>> torch.nansum(x), torch.nanmean(x)
  (tensor(nan), tensor(nan))
  >>> torch.linalg.vector_norm(torch.ones(10**4, 10**4), 1)
  tensor(100000000.)
  ```
- On ROCm, `torch.nn.functional.grouped_mm` now picks the CK-Tile or the default hipBLASLt backend per call with a heuristic when `ROCM_ALLOW_GROUP_GEMM_CK_TILE` is unset ([#204242](https://github.com/pytorch/pytorch/pull/204242))

  Before, CK-Tile ran only with `ROCM_ALLOW_GROUP_GEMM_CK_TILE=1`. Now the variable has three states: `1` always uses CK-Tile (unchanged), unset lets a shape-based heuristic choose between CK-Tile and the default backend (about 11% faster for fp16/bf16 on MI355X), and `0` never uses CK-Tile. CK-Tile is also tried before the older CK backend, so users of `ROCM_ALLOW_GROUP_GEMM_CK=1` who want CK for every shape must also set `ROCM_ALLOW_GROUP_GEMM_CK_TILE=0`. To restore the 2.15 default, set `ROCM_ALLOW_GROUP_GEMM_CK_TILE=0`.

  Version 2.15:
  ```bash
  # CK-Tile never used unless requested
  python train.py
  # CK backend for every grouped GEMM
  ROCM_ALLOW_GROUP_GEMM_CK=1 python train.py
  ```

  Version 2.16:
  ```bash
  # Heuristic picks CK-Tile or hipBLASLt per call
  python train.py
  # Restore the 2.15 default
  ROCM_ALLOW_GROUP_GEMM_CK_TILE=0 python train.py
  # CK backend for every grouped GEMM
  ROCM_ALLOW_GROUP_GEMM_CK=1 ROCM_ALLOW_GROUP_GEMM_CK_TILE=0 python train.py
  ```
  <!-- REVIEW: needs ROCm hardware to run; the env var semantics come from the merged diff's comments and tests. Check whether this belongs in bc breaking or in performance, since the 2.15 default stays reachable with one env var. -->
### deprecation
- MAGMA is no longer used on CUDA for `torch.linalg.lu_factor(..., pivot=False)` and `torch.linalg.ldl_factor(..., hermitian=True)`, completing the MAGMA deprecation for CUDA linear algebra ([#195439](https://github.com/pytorch/pytorch/pull/195439), [#201844](https://github.com/pytorch/pytorch/pull/201844), [#201048](https://github.com/pytorch/pytorch/pull/201048))

  This only affects code that sets `torch.backends.cuda.preferred_linalg_library("magma")`. In 2.15 that preference still routed unpivoted LU and Hermitian LDL to MAGMA. Now unpivoted LU always uses cuSOLVER and a new built-in batched kernel, and Hermitian LDL uses a new built-in kernel for complex inputs and cuSOLVER for real ones; both are faster than MAGMA. `lu_factor` warns once while MAGMA is preferred: `linalg.lu_factor: MAGMA, as a linear algebra backend, is deprecated and will be removed in future releases. linalg.lu_factor will try dispatching to cuSOLVER instead. If you see any error messages, please, file an issue on GitHub.` To avoid the warning, use the default or cuSOLVER backend.

  ```python
  torch.backends.cuda.preferred_linalg_library("magma")
  LU, pivots = torch.linalg.lu_factor(A, pivot=False)  # 2.15: MAGMA; 2.16: cuSOLVER + UserWarning
  torch.backends.cuda.preferred_linalg_library("default")  # recommended
  ```
  <!-- REVIEW: needs a CUDA build with MAGMA to run. On ROCm, ldl_factor still uses MAGMA when preferred and its warning names "linalg.eig" instead of "linalg.ldl_factor" (`aten/src/ATen/native/cuda/linalg/BatchLinearAlgebra.cpp`, `ldl_factor_kernel`); on CUDA, ldl_factor ignores the MAGMA preference without a warning. Confirm the wording. -->
### new features
### improvements
- Add fp32 support to the ROCm CK-Tile grouped GEMM backend on gfx942 and gfx950 ([#202073](https://github.com/pytorch/pytorch/pull/202073))
- With `torch.backends.cuda.preferred_blas_library("ck")` on ROCm, hand GEMMs that CK cannot run to the default BLAS backend instead of raising, honor `beta` in `addmm`/`baddbmm`, and enable fp16 on gfx9. Before, fp16 and fp64 GEMMs returned uninitialized memory, `addmm` dropped the bias, and unsupported shapes raised `device_gemm ... does not support this GEMM problem` ([#202096](https://github.com/pytorch/pytorch/pull/202096))
- Add an `out=` overload for `torch._grouped_mm` (`aten::_grouped_mm.out`), with CUDA, CPU, MPS and XPU kernels and DTensor sharding support, so exported programs that use it can be converted to out variants (e.g. for ExecuTorch) ([#205129](https://github.com/pytorch/pytorch/pull/205129))
- Support `torch._weight_int4pack_mm` and `torch._convert_weight_to_int4pack` on ROCm RDNA3 and RDNA4 (gfx11, gfx12) and gfx1250 GPUs, and speed up int4 matmul on CDNA GPUs by applying scales once per quantization group ([#201248](https://github.com/pytorch/pytorch/pull/201248))
### bug fixes
- Fix silently wrong forward-mode AD for `torch.linalg.householder_product` (second order), `torch.triangular_solve` and `torch.cholesky_solve`, including crashes in `torch.func.hessian` and `jacfwd(jacfwd(...))` with respect to a broadcast `A` ([#199656](https://github.com/pytorch/pytorch/pull/199656), [#198602](https://github.com/pytorch/pytorch/pull/198602))
- Restrict `torch.cholesky_solve` gradients and tangents to the triangle of the factor it reads; the unread triangle now gets a zero derivative ([#202468](https://github.com/pytorch/pytorch/pull/202468))
- Fix `torch.linalg.lstsq` on empty inputs: CPU `gels` residuals for `n == 0` are now `||B||^2` instead of 0, `gelsy` reports the rank of `A` with no right-hand sides, `gelsd`/`gelss` no longer segfault with no right-hand sides, and unused `out=` tensors come back empty ([#199696](https://github.com/pytorch/pytorch/pull/199696))
- Fix `torch.linalg.lstsq` on CUDA and ROCm writing past the end of its `info` buffer and missing rank-deficient matrices when `A`'s batch broadcasts against `B` ([#203043](https://github.com/pytorch/pytorch/pull/203043))
- Fix silently wrong batched `torch.linalg.solve_triangular` results on CUDA when `B` has at least 524281 columns, and restrict that slow workaround to CUDA < 12.1 as intended ([#187717](https://github.com/pytorch/pytorch/pull/187717))
- Fix `hipErrorInvalidConfiguration` and similar failures in batched `torch.linalg.inv`, `solve`, `qr`, `cholesky`, `lstsq` and related ops with more than 65535 matrices ([#192612](https://github.com/pytorch/pytorch/pull/192612))
- Fix `torch.linalg.eig` and `torch.linalg.eigvals` overwriting column-major CUDA inputs (for example `A.mT`) ([#206233](https://github.com/pytorch/pytorch/pull/206233))
- Fix inaccurate small singular values from `torch.linalg.svd` and `torch.linalg.svdvals` on ROCm for ill-conditioned matrices by recomputing them with a more accurate algorithm ([#199396](https://github.com/pytorch/pytorch/pull/199396))
- Fix `rocblas_status_memory_error` in batched real `torch.linalg.eigh` on ROCm when the caching allocator holds most of the device memory ([#199196](https://github.com/pytorch/pytorch/pull/199196))
- Fix `torch.geqrf(..., out=...)` restriding empty `out` tensors that already have the right shape ([#206909](https://github.com/pytorch/pytorch/pull/206909))
- On ROCm, re-check on every call whether `addmm` may use hipBLASLt, so switching the preferred BLAS backend at runtime takes effect ([#202594](https://github.com/pytorch/pytorch/pull/202594))
- Fix TunableOp reusing a GEMM solution tuned for a different activation epilogue or bias layout. Results-file rows for `_addmm_activation` (including the `nn.TransformerEncoderLayer` fast path), and on CUDA for `addmm` with a contiguous `(1, N)` input, get new keys and are retuned once; delete the results file to start clean ([#204036](https://github.com/pytorch/pytorch/pull/204036))
- Close the TunableOp results file when result writes stop (for example after `torch.cuda.tunable.enable(False)` or `set_filename()`) and reopen it after results are cleared, so the file can be moved or deleted while the process runs ([#202380](https://github.com/pytorch/pytorch/pull/202380), [#203516](https://github.com/pytorch/pytorch/pull/203516))
### performance
- Speed up unpivoted batched LU (`torch.linalg.lu_factor(..., pivot=False)`) on CUDA by 3-7x for matrices of size 256 to 1024 ([#193404](https://github.com/pytorch/pytorch/pull/193404))
- Use oneDNN int8 matmul for `torch._int_mm` on AArch64 CPUs with SVE and I8MM, up to 70x faster for `M` of 4 or more ([#200389](https://github.com/pytorch/pytorch/pull/200389))
- Speed up `torch.linalg.lu_factor` on CUDA for batched rectangular inputs with at most 1024 rows, which previously looped over cuSOLVER one matrix at a time, and fix its handling of all-NaN columns ([#204630](https://github.com/pytorch/pytorch/pull/204630))
### docs
- Fix the `Args` and `References` section headers in the `torch.svd_lowrank` and `torch.pca_lowrank` docs, which rendered as literal blocks ([#204538](https://github.com/pytorch/pytorch/pull/204538))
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
