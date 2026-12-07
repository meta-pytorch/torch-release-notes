
# Release notes worksheet: xpu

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

## xpu
### bc breaking
- `torch.xpu.get_device_properties()` renames `has_subgroup_matrix_multiply_accumulate_tensor_float32` to `has_subgroup_matrix_multiply_accumulate_tf32` ([#202189](https://github.com/pytorch/pytorch/pull/202189))

  The old name queried an OpenCL extension that does not exist, so it was `False` on every device. The new name queries `cl_intel_subgroup_matrix_multiply_accumulate_tf32`, which matches the Khronos spec and reports real hardware support. The `torch.xpu.get_device_capability()` dictionary key changes the same way. Code that reads the old attribute now raises `AttributeError`; read `has_subgroup_matrix_multiply_accumulate_tf32` instead.

  Version 2.15:
  ```python
  >>> props = torch.xpu.get_device_properties(0)
  >>> props.has_subgroup_matrix_multiply_accumulate_tensor_float32
  False
  ```

  Version 2.16:
  ```python
  >>> props = torch.xpu.get_device_properties(0)
  >>> props.has_subgroup_matrix_multiply_accumulate_tf32
  True  # on devices that support tf32 DPAS
  >>> props.has_subgroup_matrix_multiply_accumulate_tensor_float32
  AttributeError: 'torch._C._XpuDeviceProperties' object has no attribute 'has_subgroup_matrix_multiply_accumulate_tensor_float32'
  ```
  <!-- REVIEW: Not run; it needs an XPU device (the CPU wheels have no _XpuDeviceProperties). The rename was checked in the diff. Confirm the AttributeError text and the True value on a device with tf32 DPAS. -->
### deprecation
- `at::xpu::getGlobalIdxFromDevice` and `XPUHooksInterface::getGlobalIdxFromDevice` are deprecated and will be removed in 2.18 ([#204022](https://github.com/pytorch/pytorch/pull/204022))

  The torch XPU device index now equals the SYCL device index within the platform, so C++ code no longer needs to map one to the other. Calls to these functions now produce a compile-time deprecation warning: `at::xpu::getGlobalIdxFromDevice() is deprecated since 2.16 and will be removed in 2.18. The SYCL index within the platform equals the torch device index, so use the torch device index instead.`

  Version 2.15:
  ```cpp
  int32_t sycl_idx = at::xpu::getGlobalIdxFromDevice(device_index);
  ```

  Version 2.16:
  ```cpp
  // The torch device index is the SYCL device index within the platform.
  auto sycl_idx = device_index;
  ```
  <!-- REVIEW: C++ compile-time warning on XPU builds only; not compiled here. Confirm the replacement snippet with the XPU maintainers. -->
### new features
- Support training with `scaled_dot_product_attention` on XPU: the oneDNN-based overrideable SDPA backend now provides the forward and backward passes for training ([#162454](https://github.com/pytorch/pytorch/pull/162454))
- Add oneDNN-backed `torch.nn.functional.grouped_mm` and `scaled_grouped_mm` for 2D x 3D inputs on XPU ([#195427](https://github.com/pytorch/pytorch/pull/195427))
  <!-- REVIEW: Merge this with #195428 (the aten enablement, now in result_linalg_frontend.md) into one entry, and confirm which dtypes ship (the PR lists fp16/bf16/fp32/fp8/mxfp8/mxfp4/nvfp4). -->
### improvements
- Support interprocess events (`interprocess=True`) for the device-generic `torch.Event` on XPU; requires a PyTorch build with SYCL compiler 2026.2 or later and is not supported on Windows ([#193165](https://github.com/pytorch/pytorch/pull/193165))
- Support sharing XPU memory allocated from expandable segments across processes ([#201169](https://github.com/pytorch/pytorch/pull/201169), [#201041](https://github.com/pytorch/pytorch/pull/201041))
- Shorten the sampling interval of `torch.xpu.utilization`, `torch.xpu.power_draw` and `torch.xpu.memory_usage` from 150 ms to the driver-recommended 100 ms, so each call returns sooner ([#198401](https://github.com/pytorch/pytorch/pull/198401))
- Support fp32 scales with bf16 and fp16 activations in `torch._weight_int4pack_mm_with_scales_and_zeros` on XPU ([#194692](https://github.com/pytorch/pytorch/pull/194692))
- Support `float8_e8m0fnu` scales for 1x128 and 128x128 blockwise FP8 scaling in `torch._scaled_mm` on XPU, enabling DeepSeek-V4 FP8 checkpoints on Intel GPUs ([#195565](https://github.com/pytorch/pytorch/pull/195565))
- Update the torch-xpu-ops pin, which registers `sspaddmm.out` on XPU, removes a host sync in the embedding backward (enabling XPU graphs) and speeds up channels-last `batch_norm` for small channel counts ([#200708](https://github.com/pytorch/pytorch/pull/200708))
- Collect peer-to-peer memory copies in XPU profiler traces; they appear as `gpu_memcpy` events with source and destination device metadata, as on CUDA ([#198861](https://github.com/pytorch/pytorch/pull/198861))
- Raise the usable memory fraction on Linux discrete Intel GPUs from 0.95 to 0.98 with drivers newer than 1.18.40196 ([#202689](https://github.com/pytorch/pytorch/pull/202689))
  <!-- REVIEW: module: xpu; values confirmed in diff -->
- Upgrade oneDNN for XPU to v3.14, which improves performance on Intel GPU D-Series, SDPA training subgraphs and grouped matmul with small group sizes ([#202196](https://github.com/pytorch/pytorch/pull/202196))
- Raise `RuntimeError: Both events must be on the same device.` from `torch.xpu.Event.elapsed_time` when the two events are on different devices, which used to return a meaningless value ([#203160](https://github.com/pytorch/pytorch/pull/203160))
  <!-- REVIEW: new TORCH_CHECK in c10/xpu/XPUEvent.h; fixes intel/torch-xpu-ops#5680 -->
- Use the PyTorch device index as the DLPack `device_id` for XPU tensors, as CUDA does, and stop requiring a data pointer to map a DLPack XPU device back to a PyTorch device ([#203552](https://github.com/pytorch/pytorch/pull/203552))
  <!-- REVIEW: Previously device_id was the SYCL global device index. Check whether that ever differed from the PyTorch index in practice; if it did, other DLPack consumers see a new device_id. -->
- Update torch-xpu-ops: support unsigned integer types in `_foreach_copy_`, avoid extra copies in FFT `out=` kernels, speed up random number generation, and keep the sign of fp16 `-0.0` when converting to float8 ([#204228](https://github.com/pytorch/pytorch/pull/204228))
- Support `zero_()` on XPU for dtypes without a fill kernel, such as `torch.bits8`, `torch.bits16` and `torch.float4_e2m1fn_x2` ([#202337](https://github.com/pytorch/pytorch/pull/202337))
- Support `torch.hash_tensor` with `out=` on XPU ([#204393](https://github.com/pytorch/pytorch/pull/204393))
- Update torch-xpu-ops with fixes for a SIGFPE crash in sparse COO multiplication, float16 overflow in `layer_norm` and `rms_norm` backward for large inputs, and `out=` results of CSR `add` and `addmm`; faster FFT, LayerNorm, channels-last BatchNorm statistics, min/max/argmin/argmax reductions and foreach ops; and Nova Lake S and Crescent Island in the default Linux AOT targets ([#205300](https://github.com/pytorch/pytorch/pull/205300), [#206469](https://github.com/pytorch/pytorch/pull/206469))
  <!-- REVIEW: Both pin bumps are summarized from their PR bodies; #205300 also lists narrow_copy.out, left out because #202200, which registered it for XPU, was reverted. Confirm "cri" means Crescent Island. -->
### bug fixes
- Fix `torch.xpu.temperature`, `clock_rate`, `power_draw`, `utilization`, `memory_usage`, `device_memory_used` and `torch.xpu.list_gpu_processes` reporting another device's data when Level Zero Sysman enumerates devices in a different order than SYCL, or when integrated and discrete GPUs use separate drivers on Windows ([#198337](https://github.com/pytorch/pytorch/pull/198337), [#198369](https://github.com/pytorch/pytorch/pull/198369), [#198400](https://github.com/pytorch/pytorch/pull/198400))
- Fix `torch.xpu.mem_get_info` over-reporting free memory on integrated GPUs, whose driver already accounts for the memory headroom ([#204780](https://github.com/pytorch/pytorch/pull/204780))
- Fix XPU streams created with the lowest priority (`priority=1`) failing in `record` and `wait_event` with `Unrecognized stream`, and an out-of-bounds oneDNN stream pool index for high-priority streams ([#204552](https://github.com/pytorch/pytorch/pull/204552), [#204563](https://github.com/pytorch/pytorch/pull/204563))
- Fix XPU graphs captured concurrently on different streams overwriting each other's RNG offsets, by tracking graph memory pools and RNG state per capture ID ([#190988](https://github.com/pytorch/pytorch/pull/190988))
- Fix `FakeTensorMode` (and so `torch.export`) failing on XPU tensors when PyTorch is built with XPU support but no XPU device is present, by using a fake device guard as CUDA does ([#204255](https://github.com/pytorch/pytorch/pull/204255))
- Fix FlexAttention backward under `torch.autocast` on XPU when query, key and value have different dtypes ([#200594](https://github.com/pytorch/pytorch/pull/200594))
- Fix `at::from_blob` on pinned (USM host or shared) memory with an XPU device raising `RuntimeError: ptr is not a device type pointer.` ([#206921](https://github.com/pytorch/pytorch/pull/206921))
- Fix `torch.utils.cpp_extension` SYCL builds failing with a PyTorch built by the open-source DPC++ compiler (`dpclang++`); `icpx` is still preferred when both are installed ([#203068](https://github.com/pytorch/pytorch/pull/203068))
- Register `triangular_solve.X` (`out=`) on XPU, and keep the caller's `out=` strides for zero-size batches instead of reshaping the output ([#198639](https://github.com/pytorch/pytorch/pull/198639))
  <!-- REVIEW: labeled release notes: inductor (aoti) and topic: not user facing, but the change is an XPU op registration plus an out= fix in BatchLinearAlgebra.cpp; REVIEW: linalg_frontend may fit the out= fix better -->
- Fix `torch.from_dlpack(x, device=x.device)` hitting an internal assertion for XPU tensors: the device lookup now gets the tensor's data pointer, which XPU needs to identify the device ([#178768](https://github.com/pytorch/pytorch/pull/178768))
- Fix the XPU static Triton launcher leaking every kernel it loads, so compiled XPU kernels are freed when their launchers are released ([#200890](https://github.com/pytorch/pytorch/pull/200890))
- Fix nested `torch.xpu.memory.use_mem_pool()` contexts sending allocations to the outermost pool instead of the innermost one, matching CUDA ([#201821](https://github.com/pytorch/pytorch/issues/201821)) ([#201820](https://github.com/pytorch/pytorch/pull/201820))
- Fix NaN results and `DEVICE_LOST` errors on Windows with Intel GPUs older than Battlemage (for example Arc A770M), caused by device-wide synchronization returning before queued work finished ([#197520](https://github.com/pytorch/pytorch/issues/197520)) ([#202188](https://github.com/pytorch/pytorch/pull/202188))
- Fix every allocation failing with a spurious "XPU out of memory" under `expandable_segments:True` on devices without IPC physical-memory support (such as Data Center GPU Max 1550) with oneAPI 2026.2; sharing expandable segments over IPC on such devices now raises a clear error ([#204026](https://github.com/pytorch/pytorch/pull/204026))
- Fix a race in `torch.xpu.device_count()` before XPU initialization: concurrent calls from several threads could return and cache an inflated device count, after which `torch.manual_seed()` raised `IndexError` ([#203563](https://github.com/pytorch/pytorch/pull/203563))
- Fix GPU hangs during Inductor autotuning on XPU by rejecting, at kernel load time, Triton kernels that request more shared local memory than the device has; the error is `torch.OutOfMemoryError`, so autotuning drops that config ([#201824](https://github.com/pytorch/pytorch/pull/201824))
- Fix NaN outputs from `scaled_dot_product_attention` on XPU by updating oneDNN to v3.14.2 ([#204773](https://github.com/pytorch/pytorch/pull/204773))
- Fix the free memory that `torch.xpu.mem_get_info` reports on Intel Arc B-series and newer discrete GPUs, which did not account for the driver's page-aligned memory headroom ([#205104](https://github.com/pytorch/pytorch/pull/205104))
- Fix `torch._weight_int4pack_mm_with_scales_and_zeros` on XPU rejecting non-contiguous activations with `expect A to be contiguous`, which int4 weight-only quantized `F.linear` calls could hit ([#201722](https://github.com/pytorch/pytorch/pull/201722))
- Fix `torch._grouped_mm` and `F.grouped_mm` on XPU failing when the token dimension is zero (e.g. an MoE expert that receives no tokens) or the reduction dimension is empty ([#205611](https://github.com/pytorch/pytorch/pull/205611))
- Fix `import torch` failing with `DLL load failed while importing _C` for Windows XPU wheels installed in a venv, a regression in 2.15 ([#205808](https://github.com/pytorch/pytorch/pull/205808))
### performance
- Reduce XPU static Triton launcher host overhead by reading each kernel's sub-group size and argument count once at load instead of on every launch ([#200891](https://github.com/pytorch/pytorch/pull/200891))
- Reduce host overhead of Inductor's static kernel launcher on XPU by about 11% per launch on Battlemage and newer GPUs by submitting kernels without creating SYCL events; set `TORCHINDUCTOR_XPU_EVENTLESS_SUBMIT=0` to turn this off or `=1` to force it on ([#204059](https://github.com/pytorch/pytorch/pull/204059))
  <!-- REVIEW: PR body benchmark; env var confirmed in the diff -->
### docs
- Add Nova Lake S to the validated hardware in the Getting Started on Intel GPU guide ([#206773](https://github.com/pytorch/pytorch/pull/206773))
### devs
- Add `c10::xpu::register_host_memory` and `c10::xpu::unregister_host_memory` to pin an existing page-aligned host buffer for XPU; requires SYCL compiler 2026.2 or later ([#195819](https://github.com/pytorch/pytorch/pull/195819))
- Add `c10::xpu::memcpy_and_sync`, the XPU counterpart of `c10::cuda::memcpy_and_sync` ([#206217](https://github.com/pytorch/pytorch/pull/206217))
- Avoid deprecation warnings from the SYCL IPC API when building with oneAPI 2026.2 ([#202208](https://github.com/pytorch/pytorch/pull/202208))
- Remove the unused `torch::sycl` CMake target from the installed CMake package; projects that link it directly should link `torch::xpurt` or use `TORCH_LIBRARIES` ([#195312](https://github.com/pytorch/pytorch/pull/195312))
- Building PyTorch with XPU support now requires the oneAPI DPC++/C++ compiler 2026.1 or newer; code paths for older SYCL compilers are removed ([#206254](https://github.com/pytorch/pytorch/pull/206254))
  <!-- REVIEW: Source builds with older oneAPI compilers now fail to compile; decide whether this belongs under bc breaking, and whether the minimum is 2026.1.0 or 2026.1.1 (XPUGraph previously needed 2026.1.1). -->
### not user facing
- Make `test/functorch/test_ops.py` device-generic and run it on XPU ([#193412](https://github.com/pytorch/pytorch/pull/193412))
- Make `test_cuda_multigpu.py` device-generic (renamed `test_multigpu.py`) and run it on XPU ([#197241](https://github.com/pytorch/pytorch/pull/197241))
- Run the Kineto C++ profiler tests on XPU ([#201545](https://github.com/pytorch/pytorch/pull/201545))
### security
