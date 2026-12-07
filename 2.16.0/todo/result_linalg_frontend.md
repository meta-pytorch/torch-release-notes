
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
- [linalg] Fix SVD driver validation and ROCm fallback semantics ([#198465](https://github.com/pytorch/pytorch/pull/198465))
- Use cascade summation for CPU vector norms with ord 0, 1 and 2 ([#202533](https://github.com/pytorch/pytorch/pull/202533))
- [ROCm]: Add Group Gemm Backend Selection Heuristic ([#204242](https://github.com/pytorch/pytorch/pull/204242))
### deprecation
### new features
### improvements
### bug fixes
- Fix second-order JVP for householder product and add regression test ([#199656](https://github.com/pytorch/pytorch/pull/199656))
- Handle empty linalg.lstsq inputs in shared code ([#199696](https://github.com/pytorch/pytorch/pull/199696))
- [CUDA] solve_triangular: fix silently wrong batched results and slowness in large-RHS workaround ([#187717](https://github.com/pytorch/pytorch/pull/187717))
### performance
### docs
### devs
### Untopiced
- [ROCm] Recompute ill-conditioned SVDs that rocSOLVER gesvdj gets wrong ([#199396](https://github.com/pytorch/pytorch/pull/199396))
- [CUDA][LinAlg] nopiv LU - improve performance for batched moderate size (<= 1024) inputs ([#193404](https://github.com/pytorch/pytorch/pull/193404))
- [MAGMA][CUDA] lu_factor(pivot=False): deprecate MAGMA and dispatch to CUSOLVER unconditionally ([#195439](https://github.com/pytorch/pytorch/pull/195439))
- [AARCH64] Use oneDNN jit:int8 matmul for torch._int_mm ([#200389](https://github.com/pytorch/pytorch/pull/200389))
- [ROCm][CUDA] Fix hipErrorInvalidConfiguration for large batched linear algebra operations (#192508) ([#192612](https://github.com/pytorch/pytorch/pull/192612))
- Fix forward AD of triangular_solve and cholesky_solve ([#198602](https://github.com/pytorch/pytorch/pull/198602))
- [ROCm] CK GEMM: fall back instead of raising, honor beta, enable fp16 ([#202096](https://github.com/pytorch/pytorch/pull/202096))
- [ROCm] Re-evaluate the addmm Lt disable on every call ([#202594](https://github.com/pytorch/pytorch/pull/202594))
- Size linalg.lstsq infos by the broadcast batch ([#203043](https://github.com/pytorch/pytorch/pull/203043))
- Restrict cholesky_solve derivatives to the triangle of L it reads ([#202468](https://github.com/pytorch/pytorch/pull/202468))
- [LinAlg][CUDA][MAGMA]: ldl_factor(hermitian=True): replace MAGMA kernel with a custom one ([#201048](https://github.com/pytorch/pytorch/pull/201048))
- [TunableOp] Reopen the results file after clearing results ([#203516](https://github.com/pytorch/pytorch/pull/203516))
- [ROCm] Add support for fp32 configs for CK-Tile Group GEMM backend ([#202073](https://github.com/pytorch/pytorch/pull/202073))
- [MAGMA][CUDA] linalg.ldl_factor(hermitian=True): deprecate MAGMA and dispatch to CUSOLVER unconditionally ([#201844](https://github.com/pytorch/pytorch/pull/201844))
- Promote eager and backend test skips to collection ([#203627](https://github.com/pytorch/pytorch/pull/203627))
- [ROCm][TunableOp] Include activation epilogue in GemmAndBiasParams signatures ([#204036](https://github.com/pytorch/pytorch/pull/204036))
- [xpu][2/N] Enable aten grouped_mm and scaled_grouped_mm_v2 2dx3d with OneDNN ([#195428](https://github.com/pytorch/pytorch/pull/195428))
- Preserve strides for correctly shaped empty geqrf outputs ([#206909](https://github.com/pytorch/pytorch/pull/206909))
### not user facing
- [1/N][Test] linalg: split CUDA-only tests into TestLinalgCudaOnly ([#197243](https://github.com/pytorch/pytorch/pull/197243))
- Unskip vector norm CPU tests on AArch64 ([#202237](https://github.com/pytorch/pytorch/pull/202237))
- [ROCm] Allocate batched rocSOLVER syevd workspace from the caching allocator ([#199196](https://github.com/pytorch/pytorch/pull/199196))
- [2/N][Test] linalg: split CPU-only tests into TestLinalgCpu ([#197244](https://github.com/pytorch/pytorch/pull/197244))
- [ROCm] Relax MI200 fp16 grouped_mm gradient tolerance for alt_impl ([#203673](https://github.com/pytorch/pytorch/pull/203673))
- [ROCm]: Add Operator Benchmarks for Group GEMM ([#202666](https://github.com/pytorch/pytorch/pull/202666))
- [CUDA] Reuse cuSOLVER workspaces across batched QR loops ([#204826](https://github.com/pytorch/pytorch/pull/204826))
- [3/N][Test] linalg: move shared tests into TestLinalgDevice ([#197245](https://github.com/pytorch/pytorch/pull/197245))
- [TunableOp] Close the results file when result writes stop ([#202380](https://github.com/pytorch/pytorch/pull/202380))
- Clean up dead CUDA 11 test version gates ([#197779](https://github.com/pytorch/pytorch/pull/197779))
- Fix linalg.eig/eigvals mutating column-major CUDA inputs ([#206233](https://github.com/pytorch/pytorch/pull/206233))
- [XPU] Enable TestOptimRenewed in test_optim.py ([#204387](https://github.com/pytorch/pytorch/pull/204387))
### security
