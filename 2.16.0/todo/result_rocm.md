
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## rocm
### bc breaking
- On ROCm, a hipBLASLt or rocBLAS handle is now reused only on the stream it was first used on, which fixes hangs when two streams ran split-K GEMMs on one shared handle ([#202678](https://github.com/pytorch/pytorch/pull/202678))

  Before, when a thread exited, its BLAS handles went back to a device-wide pool even while its GEMMs were still running, and the next thread could take one for a different stream. hipBLASLt keeps split-K synchronization state in the handle, so two streams sharing it could spin forever. Each handle now passes only to later threads on the same stream. CUDA behavior is unchanged. On ROCm:
  - A thread now creates an internal rocBLAS handle on its first eager rocBLAS operation on each stream new to it, where before it created one per device. Creating one allocates and frees device memory, which a capture in global mode (the default `capture_error_mode`) forbids from every thread. So such an operation during another thread's global-mode capture, or during this thread's capture on a stream that has not joined it, now raises or invalidates the capture. Before such a capture, call `torch.cuda.current_blas_handle()` or run a rocBLAS operation from each thread on each stream it will use.
  - With `TORCH_CUBLAS_WORKSPACE_CACHE=1`, `torch.cuda.current_blas_handle()` returns a handle per thread and stream, and inside a capture the thread's handle for the device; before, it returned one handle per thread and device everywhere. A setting such as the pointer mode, made on the handle returned for one stream, no longer applies on other streams or inside a capture.
  - Device memory held by BLAS handles now grows with the number of streams. Handles are never freed, and each stream keeps as many handles of each kind as threads used it at once; before, a device kept only as many as were in use at once. Each hipBLASLt handle holds about 25 MiB; each internal rocBLAS handle holds 1 MiB on MI300X, or 27 MiB where rocBLAS runs GEMMs through hipBLASLt; each public rocBLAS handle holds, by default, a workspace as large as rocBLAS's own (at least 128 MiB on MI300X). Creating a rocBLAS handle synchronizes the device.
  - A thread that uses `hipStreamPerThread` now keeps its handles for it, and their memory, until the process exits; before, they passed to other threads. A one-time warning says so.
  - A stream first used during a capture can now take only the spare hipBLASLt handle that graph capture stocks, not one an exited thread left for another stream. So in a process whose worker threads have exited, a capture that forks new side streams running hipBLASLt operations, such as `torch._scaled_mm`, now raises on each such stream after the first. TunableOp under capture likewise finds no hipBLASLt handle more often and then skips its hipBLASLt candidates. Run a hipBLASLt operation on each such stream before the capture begins.

  Version 2.15:
  ```python
  # Any thread could pick up a handle another stream had used, so a worker
  # thread's first GEMM on a new stream needed no setup before a capture elsewhere.
  side = torch.cuda.Stream()
  with torch.cuda.stream(side):
      y = a @ b  # first rocBLAS op on `side`, may run while another thread captures
  ```

  Version 2.16:
  ```python
  # Create the thread's handle for each stream before any global-mode capture starts.
  side = torch.cuda.Stream()
  with torch.cuda.stream(side):
      torch.cuda.current_blas_handle()
  # ... another thread may now capture while this thread runs `a @ b` on `side`
  ```
  <!-- REVIEW: Needs a ROCm GPU and multithreaded graph capture; the snippets illustrate the author's migration note and were not run, so confirm the error a user sees when a handle is created mid-capture. -->
- On ROCm, `torch.utils.hipify` no longer rewrites `std::` math calls to the global namespace, and `torch.utils.hipify.hipify_python.replace_math_functions` is removed ([#200419](https://github.com/pytorch/pytorch/pull/200419))

  hipify rewrote `std::ceil`, `std::floor`, `std::exp`, `std::log`, `std::pow`, `std::fabs`, `std::fmod`, `std::remainder` and `std::frexp` to `::ceil` and so on in every hipified `.cu`/`.cuh` file, including host code and string literals. This was a workaround for the old hcc compiler; hip-clang has supported `std::` math in device code since 2020. ROCm C++ extensions built with `torch.utils.cpp_extension` now pass these calls to hip-clang unchanged. Code that imports `replace_math_functions` now fails with `ImportError`, and there is no replacement; write the global-namespace spelling in your source if you need it.

  Version 2.15:
  ```python
  >>> from torch.utils.hipify.hipify_python import replace_math_functions
  >>> replace_math_functions("y = std::exp(x) + std::floor(z);")
  'y = ::exp(x) + ::floor(z);'
  >>> # hipify() turned `return std::exp(x);` in a .cu file into `return ::exp(x);`
  ```

  Version 2.16:
  ```python
  >>> from torch.utils.hipify.hipify_python import replace_math_functions
  ImportError: cannot import name 'replace_math_functions' from 'torch.utils.hipify.hipify_python'
  >>> # hipify() now keeps `return std::exp(x);`
  ```
- On ROCm, MX FP8 and MX FP4 `torch.nn.functional.scaled_mm` with `SwizzleType.NO_SWIZZLE` scales now requires `M` and `N` to be multiples of 16 and `K` a multiple of 128, matching `torch._scaled_mm` ([#201012](https://github.com/pytorch/pytorch/pull/201012))

  Before, the ROCm MX path accepted any shape whose dimensions were all multiples of 32, such as `M=32, K=64, N=32`. Such shapes now raise `ValueError: M, N must be multiples of 16 and K must be a multiple of 128 for NO_SWIZZLE block-wise scaling, got M=32, N=32, K=64`. With `SwizzleType.SWIZZLE_32_8` scales (gfx950) the check is looser: only `K` must be a multiple of 32, so `M` no longer needs to be a multiple of 16 (`N` still does). To keep a rejected shape working, pad `K` to a multiple of 128, or use `SWIZZLE_32_8` scales on gfx950. `torch._scaled_mm` keeps its existing limits.

  Version 2.15:
  ```python
  >>> # a: (32, 64) float8_e4m3fn, b: (32, 64) float8_e4m3fn, scales: float8_e8m0fnu
  >>> F.scaled_mm(a, b.t(), scale_a, F.ScalingType.BlockWise1x32, scale_b, F.ScalingType.BlockWise1x32,
  ...             swizzle_a=F.SwizzleType.NO_SWIZZLE, swizzle_b=F.SwizzleType.NO_SWIZZLE)
  tensor(...)  # (32, 32) bfloat16
  ```

  Version 2.16:
  ```python
  >>> F.scaled_mm(a, b.t(), scale_a, F.ScalingType.BlockWise1x32, scale_b, F.ScalingType.BlockWise1x32,
  ...             swizzle_a=F.SwizzleType.NO_SWIZZLE, swizzle_b=F.SwizzleType.NO_SWIZZLE)
  ValueError: M, N must be multiples of 16 and K must be a multiple of 128 for NO_SWIZZLE block-wise scaling, got M=32, N=32, K=64
  ```
  <!-- REVIEW: Needs an MX-capable ROCm GPU (gfx950); the error text comes from the merged diff and the snippets were not run. -->
- On ROCm, `torch.cuda.power_draw()` now returns milliwatts, as documented and as on NVIDIA GPUs, instead of watts ([#197553](https://github.com/pytorch/pytorch/pull/197553))

  The ROCm path returned the AMD SMI socket power reading in watts, so its result was 1000 times smaller than documented. Code that multiplied the ROCm result by 1000 to get milliwatts should stop doing so.

  Version 2.15:
  ```python
  >>> torch.cuda.power_draw()  # ROCm, GPU drawing 54 W
  54
  ```

  Version 2.16:
  ```python
  >>> torch.cuda.power_draw()  # ROCm, GPU drawing 54 W
  54000
  ```
  <!-- REVIEW: Needs an AMD GPU (values come from the PR's validation table); also confirm this unit fix belongs in bc breaking rather than bug fixes. -->
- Add MX FP8/FP4 (block size 32) and NVFP4 (block size 16) `scaled_mm` support on gfx1250; gfx1250 MX calls without `SwizzleType.SWIZZLE_128`, which returned wrong results for K > 128, now fail ([#202192](https://github.com/pytorch/pytorch/pull/202192))
  <!-- REVIEW: label release notes: rocm; author's BC note says unswizzled gfx1250 MX calls are now rejected; needs gfx1250 to verify; may instead be new features plus a bug fix -->
### deprecation
### new features
- Add an opt-in CK-Tile grouped GEMM backend for `torch._grouped_mm` on ROCm, enabled with `ROCM_ALLOW_GROUP_GEMM_CK_TILE=1`; this first version supports float16 and bfloat16, was tested on MI300 and MI355X, and falls back to the existing path for inputs it does not handle ([#200307](https://github.com/pytorch/pytorch/pull/200307))
- Add a CK-Tile grouped GEMM backend for `torch.nn.functional.grouped_mm` on ROCm for fp16 and bf16, enabled with `ROCM_ALLOW_GROUP_GEMM_CK_TILE=1` (tested on MI300 and MI350) ([#200307](https://github.com/pytorch/pytorch/pull/200307))
  <!-- REVIEW: module: rocm; new opt-in backend, env var confirmed in diff -->
### improvements
- Build ROCm wheels for ROCm 10.1 and 10.2; ROCm 10.0 wheels are no longer built ([#201967](https://github.com/pytorch/pytorch/pull/201967))
  <!-- REVIEW: Labeled not user facing, but it changes the binary build matrix; confirm the 2.16 release wheels ship for ROCm 10.1 and 10.2 and whether dropping 10.0 belongs in bc breaking. -->
- Upgrade AOTriton to 0.15b, which fixes a short-sequence SDPA performance regression on gfx950 and gfx1100, fixes a gfx1201 numerical error, and adds gfx1250 and initial gfx1170/gfx1171 support ([#204115](https://github.com/pytorch/pytorch/pull/204115))
- Add gfx1170 and gfx1171 support: hipBLASLt and dense FP8 `scaled_mm` with ROCm 10.3 or newer ([#200757](https://github.com/pytorch/pytorch/pull/200757)), and the int4 `_weight_int4pack_mm` WMMA path, whose build previously failed for these targets ([#205176](https://github.com/pytorch/pytorch/pull/205176))
- Let gfx1250 use hipBLASLt when PyTorch is built against older ROCm headers but runs on a newer runtime; it previously fell back to hipBLAS, about 2.7x slower on a large BF16 GEMM ([#199879](https://github.com/pytorch/pytorch/pull/199879))
- Support rowwise-scaled FP8 `torch._scaled_mm` on Windows ROCm builds, which previously failed as unsupported ([#201712](https://github.com/pytorch/pytorch/pull/201712))
- Add the `USE_ROCM_CK_SDPA_GFX11` build option, which builds the Composable Kernel (CK) SDPA backend for gfx1100, gfx1101, gfx1102, gfx1150 and gfx1151 so it can be selected with `torch.backends.cuda.preferred_rocm_fa_library("ck")` ([#203095](https://github.com/pytorch/pytorch/pull/203095))
- Honor stream priorities inside captured CUDA graphs on ROCm 10.2 and newer ([#205744](https://github.com/pytorch/pytorch/pull/205744))
- Support `CUDAExtension(dlink=True)` and `dlink_libraries` on ROCm, which previously failed with `max() iterable argument is empty`; HIP sources are compiled with `-fgpu-rdc` and the extension is linked with hipcc ([#203468](https://github.com/pytorch/pytorch/pull/203468))
- Enable device-side `alltoall` and `broadcast` in the rocSHMEM Triton backend ([#202454](https://github.com/pytorch/pytorch/pull/202454))
- Add `TokenSwitchMoRI`, a MoRI EP v2 backend for the private token-switch MoE dispatch/combine API on ROCm (intranode, MI355X) ([#201225](https://github.com/pytorch/pytorch/pull/201225))
  <!-- REVIEW: label `release notes: rocm`; the API lives in the private `torch.distributed._token_switch` module, so the owner may prefer not user facing -->
- Expose `shared_memory_per_block_optin` in `torch.cuda.get_device_properties()` on ROCm 6.0 and later ([#198198](https://github.com/pytorch/pytorch/pull/198198))
- Add channels-last `conv3d` candidates to the ROCm CK convolution backend, and decline grouped convolutions, which gave wrong results ([#201285](https://github.com/pytorch/pytorch/pull/201285))
- Add opt-in round-to-nearest-even rounding of FP32 GEMM inputs to TF32 on MI300 (gfx942), enabled with `TORCH_GFX942_ENABLE_RN=1` when TF32 is enabled, so `mm`, `addmm`, `linear`, `bmm` and `baddbmm` match NVIDIA TF32 rounding instead of truncating ([#200788](https://github.com/pytorch/pytorch/pull/200788))
  <!-- REVIEW: the PR calls this path private; confirm the env var should be advertised in the release notes. -->
- Support rocSHMEM on gfx1250 (MI450); rocSHMEM initialization previously failed with `device kernel image is invalid` ([#202501](https://github.com/pytorch/pytorch/pull/202501))
- Enable Composable Kernel (CK) SDPA kernels on gfx1250 (MI450) ([#205552](https://github.com/pytorch/pytorch/pull/205552))
### bug fixes
- Fix wrong outputs and gradients from the CK memory-efficient attention backend with `is_causal=True` when query and key lengths differ ([#204400](https://github.com/pytorch/pytorch/pull/204400))
- Fix CK memory-efficient attention training with dropout failing in the backward with `expected scalar type UInt64 but found Long` ([#204756](https://github.com/pytorch/pytorch/pull/204756))
- Fix wrong gradients, NaNs or illegal memory accesses in the CK SDPA flash-attention backward on MI355X (gfx950) for single-query inputs with head dims 65 to 128 ([#202097](https://github.com/pytorch/pytorch/pull/202097))
- Fix mixed-dtype `torch.add` and similar ops with a bf16/fp16 output and an fp32 input (for example `x_bf16.add_(y_f32)`) rounding the fp32 input to the output dtype first on tensors of 16384 or more elements, which made results depend on tensor size ([#202782](https://github.com/pytorch/pytorch/pull/202782))
- Fix `sort` and `argsort` on expanded bool tensors raising "more than one element of the written-to tensor refers to a single memory location" ([#202517](https://github.com/pytorch/pytorch/pull/202517))
- Fix MIOpen convolutions failing with `hipErrorStreamCaptureInvalidated` when a shape is first seen inside CUDA graph capture ([#201481](https://github.com/pytorch/pytorch/pull/201481)), and out-of-memory errors when MIOpen's algorithm search requested a workspace larger than the largest allocatable block ([#205528](https://github.com/pytorch/pytorch/pull/205528))
- Fix TunableOp raising `HIPBLAS_STATUS_INVALID_VALUE when calling hipblaslt_ext::getAllAlgos` on GPUs that hipBLASLt ships no kernels for, such as gfx103X; it now tunes with rocBLAS there ([#200850](https://github.com/pytorch/pytorch/pull/200850))
- Fix `torch.cuda.device_count()` returning 0 when `HIP_VISIBLE_DEVICES` or `CUDA_VISIBLE_DEVICES` lists GPU UUIDs on boards where amd-smi's serial differs from the HIP UUID, such as some MI300X ([#202811](https://github.com/pytorch/pytorch/pull/202811))
- Fix `at::cuda::getDeviceFromPtr` returning the invalid device `cuda:-2` for ordinary host pointers on ROCm 6.0 and newer; it now rejects them as on CUDA ([#198678](https://github.com/pytorch/pytorch/pull/198678))
- Fix `torch::cuda::is_available()` returning `false` in LibTorch C++ programs on Windows ROCm because the linker dropped `torch_hip.dll` ([#201445](https://github.com/pytorch/pytorch/pull/201445))
- Fix `torch.profiler` on ROCm segfaulting at process exit when a session is still running ([#202665](https://github.com/pytorch/pytorch/pull/202665)), and missing GPU kernel events from short sessions and CUDA graph replays; the profiler now waits up to `ROCPROF_DISPATCH_RECORD_WAIT_MSECS` (default 20 ms, 0 restores the old behavior) for in-flight kernel records when stopping ([#202758](https://github.com/pytorch/pytorch/pull/202758))
- Fix building ROCm C++ extensions with `torch.utils.cpp_extension`:
  - hipify silently skipping sources on Windows `subst` drives or behind symlinks, which left CUDA headers for hipcc and failed with `fatal error: 'cuda_runtime_api.h' file not found` ([#194641](https://github.com/pytorch/pytorch/pull/194641))
  - hipify not converting sources and headers on Windows, and crashing when sources and the build directory are on different drives ([#199665](https://github.com/pytorch/pytorch/pull/199665))
  - Windows JIT builds passing MSVC-style `extra_cflags` such as `/O2` to hipcc; `--offload-arch` and `-fgpu-rdc` in `extra_cuda_cflags` now also replace the default architecture flags instead of adding to them ([#202503](https://github.com/pytorch/pytorch/pull/202503))
  - builds failing in libstdc++ headers on distributions that install ROCm under `/usr`, such as Fedora, because `-isystem /usr/include` was passed ([#202518](https://github.com/pytorch/pytorch/pull/202518))
- Fix wrong GEMM results on pre-gfx950 GPUs (such as MI300) from CK instances with `K1 >= 32`, which compile to empty kernels yet won autotuning ([#203869](https://github.com/pytorch/pytorch/pull/203869))
- Fix a segfault in `torch._grouped_mm` on ROCm under sustained load when the Composable Kernel path is enabled (builds with `USE_ROCM_CK_GEMM`, run with `ROCM_ALLOW_GROUP_GEMM_CK=1`): the group offsets are now copied to the host before the kernel descriptors are built ([#200375](https://github.com/pytorch/pytorch/pull/200375))
- Fix the ROCm CK backend of variable-length attention forward ignoring `seqused_k`, which made it attend to the padding of padded KV slots; it now matches AOTriton and CUDA FlashAttention 2 ([#200717](https://github.com/pytorch/pytorch/pull/200717))
- Fix scaled dot product attention backward with head dimensions above 192 being rejected for AOTriton on gfx1200, which was treated as NVIDIA SM120 ([#198619](https://github.com/pytorch/pytorch/pull/198619))
- Fix hangs in hipBLASLt split-K GEMMs that ran on a newly created handle before its synchronizer finished zeroing ([#203854](https://github.com/pytorch/pytorch/pull/203854))
- Fix NaN or garbage gradients from MIOpen `ctc_loss` at padded time steps when input lengths vary across the batch ([#202538](https://github.com/pytorch/pytorch/pull/202538))
- Fix `torch_shm_manager` failing to load from ROCm wheels, which broke `file_system` tensor sharing in `torch.multiprocessing`; it no longer links `libshm` ([#204661](https://github.com/pytorch/pytorch/pull/204661))
- Fix `torch.utils.cpp_extension` HIP builds failing with `Could not find libhipcxx!` on ROCm releases whose hipCUB and rocThrust depend on libhipcxx, by adding `${ROCM_HOME}/include/hipccl` to the include paths ([#206478](https://github.com/pytorch/pytorch/pull/206478))
- Fix expandable-segment IPC imports in the caching allocator failing with `hipErrorInvalidValue` on ROCm 7.0.2 builds that backport the ROCm 7.1 `hipMemImportFromShareableHandle` behavior ([#205966](https://github.com/pytorch/pytorch/pull/205966))
### performance
- Speed up `torch.cumsum` and `torch.cumprod` over the last dimension and on 1-D tensors on gfx950 and gfx1250, about 7x to 8x by geometric mean ([#206268](https://github.com/pytorch/pytorch/pull/206268))
- Speed up `torch.stft` 1.1x to 2.2x and reduce its peak memory by no longer copying the input of every forward FFT ([#199834](https://github.com/pytorch/pytorch/pull/199834))
- Speed up single-block `torch.topk` by about 1.04x to 1.09x ([#199848](https://github.com/pytorch/pytorch/pull/199848)), and make the FlyDSL `torch.topk` kernel on gfx950 compile once for all row lengths and run up to 1.6x faster on long rows ([#205550](https://github.com/pytorch/pytorch/pull/205550))
- Speed up elementwise kernels on tensor tails: same-dtype ops on remainders of up to 1024 elements ([#202197](https://github.com/pytorch/pytorch/pull/202197)), and mixed fp32/bf16/fp16 ops on the partial last block, about 85% faster ([#202201](https://github.com/pytorch/pytorch/pull/202201))
- Reduce memory use of the CK flash-attention backward by not allocating an unused `O(seqlen^2)` bias-gradient buffer, which ran out of memory at long sequence lengths ([#204651](https://github.com/pytorch/pytorch/pull/204651))
- Speed up `torch.topk` on ROCm gfx950 (MI355) with FlyDSL installed by extending the FlyDSL kernels from fp32 with `largest=True` to fp16, bf16, int32, int16 and int8 and to `largest=False`; within its dispatch gates it averages 2.44x faster than ATen (1.96x with deterministic algorithms) ([#204288](https://github.com/pytorch/pytorch/pull/204288))
- Speed up `torch.topk`, `torch.kthvalue`, `torch.median` and `torch.nanmedian` on ROCm for slices that fit in a single block (geomean 1.4x to 3.2x on MI355X and Radeon Pro W7800) ([#200328](https://github.com/pytorch/pytorch/pull/200328))
- Add per-platform kernel configurations and a load-cost heuristic to the CK-Tile grouped GEMM backend, making fp16 and bf16 `F.grouped_mm` forward 1.06x-1.12x faster than the default hipBLASLt path on MI300X and MI355X ([#200640](https://github.com/pytorch/pytorch/pull/200640))
- Speed up `index_add_` (and therefore `index_select` backward) on gfx942 and gfx950 for inputs with many duplicate indices with a sorted-reduction path, 5.6x faster (geomean) on MI350X ([#200477](https://github.com/pytorch/pytorch/pull/200477))
- Speed up `torch.nn.functional.grouped_mm` on ROCm's CK-Tile backend with per-architecture kernel configs and a config-selection heuristic for bf16/fp16 on MI300X and MI355X, up to 1.30x faster forward and 1.39x faster backward ([#200640](https://github.com/pytorch/pytorch/pull/200640))
- Speed up `torch.topk` on ROCm for fp32 `largest=True` inputs that use the FlyDSL radix-select kernel, by 12% geomean and up to 63% on gfx950 ([#204687](https://github.com/pytorch/pytorch/pull/204687))
- Speed up the FlyDSL radix `torch.topk` kernel on ROCm by 1.47x (geometric mean on MI350X) with a two-level threshold scan ([#206351](https://github.com/pytorch/pytorch/pull/206351))
### docs
### devs
- Add the `TORCH_CK_GEMM_ARCH_LIST` build variable (default `gfx90a;gfx942;gfx950`) to choose which architectures build and use the Composable Kernel GEMM backend ([#201113](https://github.com/pytorch/pytorch/pull/201113))
- Keep a HIP compiler that a project already set, through `-DCMAKE_HIP_COMPILER` or by enabling HIP before `find_package(Torch)`; before, LoadHIP replaced it and CMake reconfigured without the user's options ([#201449](https://github.com/pytorch/pytorch/pull/201449))
- Fix Windows ROCm wheels built with scikit-build-core missing `libomp140.x86_64.dll` ([#191629](https://github.com/pytorch/pytorch/pull/191629)) and, with Flash Attention, `aotriton_v2.dll` and `liblzma.dll`, which made `import torch` fail with WinError 126 ([#200931](https://github.com/pytorch/pytorch/pull/200931))
- Fix building the int4 `_weight_int4pack_mm` WMMA kernel for the gfx1250-strict target ([#205584](https://github.com/pytorch/pytorch/pull/205584))
- Fix ROCm source builds whose `PYTORCH_ROCM_ARCH` includes architectures that CK tile does not support (such as gfx1010 or gfx900) together with gfx942 or gfx950: `AsyncMM.hip` is now compiled only for gfx942 and gfx950 ([#200054](https://github.com/pytorch/pytorch/pull/200054))
- Restore per-configuration HIP optimization flags on Windows, so ROCm builds with multi-config generators such as Ninja Multi-Config compile HIP code with `-O` flags again ([#201482](https://github.com/pytorch/pytorch/pull/201482))
- Fix ROCm source builds that use TheRock and skip wheel repair failing at `import torch` with a missing `librocm_sysdeps_liblzma.so.5`, by giving AOTriton an RPATH to TheRock's sysdeps ([#204064](https://github.com/pytorch/pytorch/pull/204064))
- Fix ROCm builds on ppc64le with ROCm 7.14 by updating composable_kernel to include the `FastGeluAsm` host-compilation fix ([#203671](https://github.com/pytorch/pytorch/pull/203671))
### not user facing
- [ROCm][Windows] Fix ROCm Windows profiler-dependent tests ([#202047](https://github.com/pytorch/pytorch/pull/202047))
- Fix batched eig test ordering ([#202067](https://github.com/pytorch/pytorch/pull/202067))
### security
