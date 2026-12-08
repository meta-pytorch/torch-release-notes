
# Release notes worksheet: rocm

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

## rocm
### bc breaking
- On ROCm, a hipBLASLt or rocBLAS handle is now reused only on the stream it first ran on, which fixes hangs when two streams ran split-K GEMMs on one shared handle ([#202678](https://github.com/pytorch/pytorch/pull/202678))

  Each thread now creates its own handles on each new stream, so BLAS handle memory grows with the number of streams (about 25 MiB per hipBLASLt handle). Creating a handle during another thread's global-mode CUDA graph capture, or running a hipBLASLt op on a new side stream inside a capture, now raises or invalidates the capture. Before capturing, call `torch.cuda.current_blas_handle()` or run one BLAS op from each thread on each stream it will use.

  Version 2.15:
  ```python
  with torch.cuda.stream(side):
      y = a @ b  # first BLAS op on `side`, may run while another thread captures
  ```

  Version 2.16:
  ```python
  with torch.cuda.stream(side):
      torch.cuda.current_blas_handle()  # before any capture starts
  ```
  <!-- REVIEW: Needs a ROCm GPU and multithreaded capture; snippets not run. Confirm the error when a handle is created mid-capture. -->
- `torch.utils.hipify` no longer rewrites `std::` math calls such as `std::exp` to `::exp`, and `torch.utils.hipify.hipify_python.replace_math_functions` is removed ([#200419](https://github.com/pytorch/pytorch/pull/200419))

  ROCm C++ extensions now pass these calls to hip-clang, which supports them; the rewrite was an old hcc workaround. Importing `replace_math_functions` raises `ImportError` and has no replacement; write `::exp` in your source if you need it.

  Version 2.15:
  ```python
  >>> from torch.utils.hipify.hipify_python import replace_math_functions
  >>> replace_math_functions("y = std::exp(x) + std::floor(z);")
  'y = ::exp(x) + ::floor(z);'
  ```

  Version 2.16:
  ```python
  >>> from torch.utils.hipify.hipify_python import replace_math_functions
  ImportError: cannot import name 'replace_math_functions' from 'torch.utils.hipify.hipify_python'
  ```
- On ROCm, MX FP8/FP4 `torch.nn.functional.scaled_mm` with `SwizzleType.NO_SWIZZLE` scales now requires `M` and `N` to be multiples of 16 and `K` a multiple of 128, as `torch._scaled_mm` does ([#201012](https://github.com/pytorch/pytorch/pull/201012))

  Shapes that were only multiples of 32 now raise `ValueError`. Pad `K` to a multiple of 128, or on gfx950 use `SwizzleType.SWIZZLE_32_8` scales, which need only `K` to be a multiple of 32.

  Version 2.15:
  ```python
  >>> F.scaled_mm(a, b.t(), sa, F.ScalingType.BlockWise1x32, sb, F.ScalingType.BlockWise1x32,
  ...             swizzle_a=F.SwizzleType.NO_SWIZZLE, swizzle_b=F.SwizzleType.NO_SWIZZLE)  # M=N=32, K=64
  tensor(...)
  ```

  Version 2.16:
  ```python
  >>> F.scaled_mm(...)  # same call
  ValueError: M, N must be multiples of 16 and K must be a multiple of 128 for NO_SWIZZLE block-wise scaling, got M=32, N=32, K=64
  ```
  <!-- REVIEW: Needs gfx950; error text is from the merged diff; snippets not run. -->
### deprecation
### new features
- Add an opt-in CK-Tile grouped GEMM backend for fp16 and bf16 `torch.nn.functional.grouped_mm` on ROCm, enabled with `ROCM_ALLOW_GROUP_GEMM_CK_TILE=1` and tuned for MI300X and MI355X ([#200307](https://github.com/pytorch/pytorch/pull/200307), [#200640](https://github.com/pytorch/pytorch/pull/200640))
- Add MX FP8/FP4 and NVFP4 `scaled_mm` on gfx1250. MX calls there require `SwizzleType.SWIZZLE_128` scales; unswizzled calls, which gave wrong results for K > 128, now fail ([#202192](https://github.com/pytorch/pytorch/pull/202192))
### improvements
- Upgrade AOTriton to 0.15b, adding gfx1250 and initial gfx1170/gfx1171 support and fixing SDPA issues on gfx950, gfx1100 and gfx1201 ([#204115](https://github.com/pytorch/pytorch/pull/204115))
- Extend gfx1250 support to hipBLASLt on newer runtimes, rocSHMEM and CK SDPA ([#199879](https://github.com/pytorch/pytorch/pull/199879), [#202501](https://github.com/pytorch/pytorch/pull/202501), [#205552](https://github.com/pytorch/pytorch/pull/205552))
- Add gfx1170/gfx1171 support for hipBLASLt, FP8 `scaled_mm` and `_weight_int4pack_mm` ([#200757](https://github.com/pytorch/pytorch/pull/200757), [#205176](https://github.com/pytorch/pytorch/pull/205176))
- Support rowwise FP8 `torch._scaled_mm` on Windows ([#201712](https://github.com/pytorch/pytorch/pull/201712))
- Honor stream priorities in captured CUDA graphs on ROCm 10.2+ ([#205744](https://github.com/pytorch/pytorch/pull/205744))
- Support `CUDAExtension(dlink=True)` and `dlink_libraries` ([#203468](https://github.com/pytorch/pytorch/pull/203468))
- Add device-side `alltoall` and `broadcast` to the rocSHMEM Triton backend ([#202454](https://github.com/pytorch/pytorch/pull/202454))
- Expose `shared_memory_per_block_optin` in `torch.cuda.get_device_properties()` ([#198198](https://github.com/pytorch/pytorch/pull/198198))
- Add channels-last `conv3d` to Inductor's CK convolution backend and skip grouped convolutions there ([#201285](https://github.com/pytorch/pytorch/pull/201285))
- Add opt-in round-to-nearest TF32 rounding on MI300 with `TORCH_GFX942_ENABLE_RN=1` ([#200788](https://github.com/pytorch/pytorch/pull/200788))
  <!-- REVIEW: the PR calls this path private; confirm the env var should be advertised. -->
- Add `torch.cuda.get_device_properties().xcc_count`, the number of XCCs (accelerator complex dies) on AMD Instinct GPUs; it is `None` on CUDA builds and before ROCm 7.0 ([#204837](https://github.com/pytorch/pytorch/pull/204837))
- Add fp32 support to the ROCm CK-Tile grouped GEMM backend on gfx942 and gfx950 ([#202073](https://github.com/pytorch/pytorch/pull/202073))
- Re-enable Inductor's Origami GEMM heuristics on ROCm 10.0 and newer when `rocm-origami` 0.0.3 or newer is installed; older versions log a warning and disable Origami ([#201122](https://github.com/pytorch/pytorch/pull/201122))
### bug fixes
- Fix CK attention: wrong causal results with unequal query/key lengths, dropout backward failing with `expected scalar type UInt64 but found Long`, gfx950 flash backward errors, and varlen ignoring `seqused_k` ([#204400](https://github.com/pytorch/pytorch/pull/204400), [#204756](https://github.com/pytorch/pytorch/pull/204756), [#202097](https://github.com/pytorch/pytorch/pull/202097), [#200717](https://github.com/pytorch/pytorch/pull/200717))
- Fix SDPA backward rejecting head dims above 192 on gfx1200 ([#198619](https://github.com/pytorch/pytorch/pull/198619))
- Fix wrong CK GEMM results before gfx950 ([#203869](https://github.com/pytorch/pytorch/pull/203869)) and a CK `torch._grouped_mm` segfault ([#200375](https://github.com/pytorch/pytorch/pull/200375))
- Fix hipBLASLt split-K GEMM hangs on new handles ([#203854](https://github.com/pytorch/pytorch/pull/203854))
- Fix size-dependent results from mixed-dtype ops such as `x_bf16.add_(y_f32)` ([#202782](https://github.com/pytorch/pytorch/pull/202782))
- Fix `sort` and `argsort` failing on expanded bool tensors ([#202517](https://github.com/pytorch/pytorch/pull/202517))
- Fix MIOpen convolutions failing under graph capture or with large workspaces, and `ctc_loss` NaN gradients ([#201481](https://github.com/pytorch/pytorch/pull/201481), [#205528](https://github.com/pytorch/pytorch/pull/205528), [#202538](https://github.com/pytorch/pytorch/pull/202538))
- Fix TunableOp failing on GPUs hipBLASLt does not support, such as gfx103X ([#200850](https://github.com/pytorch/pytorch/pull/200850))
- Fix `torch.cuda.device_count()` returning 0 for GPU UUIDs in `HIP_VISIBLE_DEVICES` ([#202811](https://github.com/pytorch/pytorch/pull/202811))
- Fix `torch.cuda.power_draw()` returning watts instead of the documented milliwatts ([#197553](https://github.com/pytorch/pytorch/pull/197553))
- Fix `torch::cuda::is_available()` in Windows LibTorch and `at::cuda::getDeviceFromPtr` on host pointers ([#201445](https://github.com/pytorch/pytorch/pull/201445), [#198678](https://github.com/pytorch/pytorch/pull/198678))
- Fix a profiler segfault at exit and missing kernel events in short sessions ([#202665](https://github.com/pytorch/pytorch/pull/202665), [#202758](https://github.com/pytorch/pytorch/pull/202758))
- Fix `torch.utils.cpp_extension` builds on Windows, with ROCm in `/usr`, and with libhipcxx ([#194641](https://github.com/pytorch/pytorch/pull/194641), [#199665](https://github.com/pytorch/pytorch/pull/199665), [#202503](https://github.com/pytorch/pytorch/pull/202503), [#202518](https://github.com/pytorch/pytorch/pull/202518), [#206478](https://github.com/pytorch/pytorch/pull/206478))
- Fix `file_system` sharing in `torch.multiprocessing` and expandable-segment IPC ([#204661](https://github.com/pytorch/pytorch/pull/204661), [#205966](https://github.com/pytorch/pytorch/pull/205966))
- With `torch.backends.cuda.preferred_blas_library("ck")` on ROCm, hand GEMMs that CK cannot run to the default BLAS backend instead of raising `device_gemm ... does not support this GEMM problem`, honor `beta` in `addmm`/`baddbmm` (the bias was dropped), enable fp16 on gfx9, and stop fp16 and fp64 GEMMs returning uninitialized memory ([#202096](https://github.com/pytorch/pytorch/pull/202096))
- On ROCm, re-check on every call whether `addmm` may use hipBLASLt, so switching the preferred BLAS backend at runtime takes effect ([#202594](https://github.com/pytorch/pytorch/pull/202594))
### performance
- Speed up `torch.topk`, `kthvalue`, `median` and `nanmedian`, and extend the gfx950 FlyDSL `topk` kernels ([#199848](https://github.com/pytorch/pytorch/pull/199848), [#200328](https://github.com/pytorch/pytorch/pull/200328), [#204288](https://github.com/pytorch/pytorch/pull/204288), [#204687](https://github.com/pytorch/pytorch/pull/204687), [#205550](https://github.com/pytorch/pytorch/pull/205550), [#206351](https://github.com/pytorch/pytorch/pull/206351))
- Speed up `cumsum`/`cumprod` on gfx950 and gfx1250, `index_add_` with duplicate indices, and `torch.stft` ([#206268](https://github.com/pytorch/pytorch/pull/206268), [#200477](https://github.com/pytorch/pytorch/pull/200477), [#199834](https://github.com/pytorch/pytorch/pull/199834))
- Speed up elementwise kernels on tensor tails ([#202197](https://github.com/pytorch/pytorch/pull/202197), [#202201](https://github.com/pytorch/pytorch/pull/202201))
- Reduce CK flash-attention backward memory at long sequences ([#204651](https://github.com/pytorch/pytorch/pull/204651))
- On ROCm, `torch.nn.functional.grouped_mm` now picks CK-Tile or the default hipBLASLt backend per call with a shape heuristic when `ROCM_ALLOW_GROUP_GEMM_CK_TILE` is unset (about 11% faster for fp16/bf16 on MI355X); `1` always uses CK-Tile and `0` never does, so set `ROCM_ALLOW_GROUP_GEMM_CK_TILE=0` to restore the 2.15 default. CK-Tile is now tried before the older CK backend, so `ROCM_ALLOW_GROUP_GEMM_CK=1` users who want CK for every shape must also set `ROCM_ALLOW_GROUP_GEMM_CK_TILE=0`; env var semantics are from the merged diff, not run on ROCm ([#204242](https://github.com/pytorch/pytorch/pull/204242))
  <!-- REVIEW: ROCm-only grouped GEMM backend selection; was drafted as bc breaking in linalg_frontend with a REVIEW asking bc breaking vs performance, and performance fits since the 2.15 default stays one env var away -->
### docs
### devs
- Add the `TORCH_CK_GEMM_ARCH_LIST` and `USE_ROCM_CK_SDPA_GFX11` build options ([#201113](https://github.com/pytorch/pytorch/pull/201113), [#203095](https://github.com/pytorch/pytorch/pull/203095))
- Keep a HIP compiler set before `find_package(Torch)` ([#201449](https://github.com/pytorch/pytorch/pull/201449))
- Fix ROCm source builds on Windows, ppc64le, TheRock and mixed `PYTORCH_ROCM_ARCH` lists ([#191629](https://github.com/pytorch/pytorch/pull/191629), [#200931](https://github.com/pytorch/pytorch/pull/200931), [#201482](https://github.com/pytorch/pytorch/pull/201482), [#203671](https://github.com/pytorch/pytorch/pull/203671), [#204064](https://github.com/pytorch/pytorch/pull/204064), [#200054](https://github.com/pytorch/pytorch/pull/200054), [#205584](https://github.com/pytorch/pytorch/pull/205584))
### not user facing
- [ROCm][Windows] Fix ROCm Windows profiler-dependent tests ([#202047](https://github.com/pytorch/pytorch/pull/202047))
- Fix batched eig test ordering ([#202067](https://github.com/pytorch/pytorch/pull/202067))
- Add `TokenSwitchMoRI`, a MoRI EP v2 backend for the private `torch.distributed._token_switch` MoE dispatch/combine API on ROCm ([#201225](https://github.com/pytorch/pytorch/pull/201225))
### security
