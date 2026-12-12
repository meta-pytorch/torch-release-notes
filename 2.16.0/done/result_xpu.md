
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## xpu
### bc breaking
- Rename the XPU device property `has_subgroup_matrix_multiply_accumulate_tensor_float32` to `has_subgroup_matrix_multiply_accumulate_tf32` ([#202189](https://github.com/pytorch/pytorch/pull/202189))

  The old name queried a nonexistent OpenCL extension and was always `False`; the new name matches the spec and reports real tf32 DPAS support, also in `torch.xpu.get_device_capability()`. The old name now raises `AttributeError`; switch to the new name.

  ```python
  p = torch.xpu.get_device_properties(0)
  p.has_subgroup_matrix_multiply_accumulate_tensor_float32  # 2.15: always False
  p.has_subgroup_matrix_multiply_accumulate_tf32  # 2.16
  ```
### deprecation
- Deprecate C++ `at::xpu::getGlobalIdxFromDevice` and `XPUHooksInterface::getGlobalIdxFromDevice`, to be removed in 2.18 ([#204022](https://github.com/pytorch/pytorch/pull/204022))

  The XPU device index now equals the SYCL index within the platform. Calls warn at compile time (`... is deprecated since 2.16`); use the device index directly.

  ```cpp
  auto idx = at::xpu::getGlobalIdxFromDevice(device_index);  // 2.15
  auto idx = device_index;  // 2.16
  ```
### new features
- Expanded Support for Attention and Mixture-of-Experts (MoE) Workloads: Support SDPA training via oneDNN, FlashAttention forward/backward, oneDNN-backed `grouped_mm` and `scaled_grouped_mm`, FP8 blockwise scaling, and INT4 weight-only matmul with BF16/FP16 activations on Intel GPUs ([#162454](https://github.com/pytorch/pytorch/pull/162454), [#181559](https://github.com/pytorch/pytorch/pull/181559), [#195427](https://github.com/pytorch/pytorch/pull/195427), [#195428](https://github.com/pytorch/pytorch/pull/195428), [#195565](https://github.com/pytorch/pytorch/pull/195565), [#194692](https://github.com/pytorch/pytorch/pull/194692))
- Enhanced Multi-Process GPU Memory Sharing (API unstable): Share expandable memory segments and `torch.Event` across processes on Intel GPUs ([#201169](https://github.com/pytorch/pytorch/pull/201169), [#201041](https://github.com/pytorch/pytorch/pull/201041), [#193165](https://github.com/pytorch/pytorch/pull/193165), [#193090](https://github.com/pytorch/pytorch/pull/193090), [#193178](https://github.com/pytorch/pytorch/pull/193178))
- Expanded XPU Profiler Coverage for Multi-GPU and Distributed Workloads: Show GPU-to-GPU copies with source and destination devices, host-side waits for GPU synchronization, and oneCCL collectives in `torch.profiler` traces on Intel GPUs ([#198861](https://github.com/pytorch/pytorch/pull/198861), [#200960](https://github.com/pytorch/pytorch/pull/200960), [#204080](https://github.com/pytorch/pytorch/pull/204080), [#206796](https://github.com/pytorch/pytorch/pull/206796))
- Fast Static Kernel Launcher for TorchInductor on XPU: Add a fast launch path for statically launched Triton kernels, reducing host overhead of `torch.compile` workloads on Intel GPUs ([#200916](https://github.com/pytorch/pytorch/pull/200916), [#201004](https://github.com/pytorch/pytorch/pull/201004))
- Expanded AOT Binary Support for Intel GPUs: Add initial AOT build support for upcoming Crescent Island (CRI) and Nova Lake-S (NVL-S) platforms; full validation is pending hardware and software stack readiness ([#206469](https://github.com/pytorch/pytorch/pull/206469))

### improvements
- Support `zero_()` for bit and float4 dtypes, `sspaddmm.out`, `torch.hash_tensor(out=)` and unsigned `_foreach_copy_` ([#202337](https://github.com/pytorch/pytorch/pull/202337), [#200708](https://github.com/pytorch/pytorch/pull/200708), [#204393](https://github.com/pytorch/pytorch/pull/204393), [#204228](https://github.com/pytorch/pytorch/pull/204228))
- Support `torch.histogramdd` on XPU ([#205645](https://github.com/pytorch/pytorch/pull/205645))
- Support bicubic interpolation in 3D (5-D input) `F.grid_sample` on XPU ([#198623](https://github.com/pytorch/pytorch/pull/198623))
- Support the `aot_inductor.weight_use_caching_allocator` option on XPU ([#201813](https://github.com/pytorch/pytorch/pull/201813))
- Improve XPU UT coverage across core, operator, `nn`, sparse, quantization, Inductor, functorch, export, distributed and profiler (87 PRs, including [#197120](https://github.com/pytorch/pytorch/pull/197120), [#201841](https://github.com/pytorch/pytorch/pull/201841), [#198474](https://github.com/pytorch/pytorch/pull/198474), [#193175](https://github.com/pytorch/pytorch/pull/193175), [#195700](https://github.com/pytorch/pytorch/pull/195700), [#193412](https://github.com/pytorch/pytorch/pull/193412), [#197182](https://github.com/pytorch/pytorch/pull/197182), [#196466](https://github.com/pytorch/pytorch/pull/196466))
- Support `FakeTensorMode` on hosts without an XPU device ([#204255](https://github.com/pytorch/pytorch/pull/204255))
- Support `torch.from_dlpack(x, device=x.device)` for XPU tensors ([#178768](https://github.com/pytorch/pytorch/pull/178768))
- Match XPU telemetry APIs such as `torch.xpu.utilization` to the right device by UUID, including on Windows with both integrated and discrete GPUs ([#198337](https://github.com/pytorch/pytorch/pull/198337), [#198369](https://github.com/pytorch/pytorch/pull/198369), [#198400](https://github.com/pytorch/pytorch/pull/198400))

### bug fixes
- Fix inaccurate free memory reported by `torch.xpu.mem_get_info` ([#204780](https://github.com/pytorch/pytorch/pull/204780), [#205104](https://github.com/pytorch/pytorch/pull/205104))
- Fix `torch.xpu.device_count()` returning and caching a wrong count when called from multiple threads before XPU initialization ([#203563](https://github.com/pytorch/pytorch/pull/203563))
- Fix errors when using XPU streams created with low or high priority ([#204552](https://github.com/pytorch/pytorch/pull/204552), [#204563](https://github.com/pytorch/pytorch/pull/204563))
- Fix concurrent XPU graph captures on different streams overwriting each other's RNG offsets ([#190988](https://github.com/pytorch/pytorch/pull/190988))
- Fix nested `torch.xpu.use_mem_pool()` not routing allocations to the innermost pool ([#201820](https://github.com/pytorch/pytorch/pull/201820))
- Fix NaNs in SDPA on XPU by upgrading oneDNN to v3.14.2 ([#204773](https://github.com/pytorch/pytorch/pull/204773))
- Fix FlexAttention backward on XPU under autocast with mixed Q/K/V dtypes ([#200594](https://github.com/pytorch/pytorch/pull/200594))
- Fix `F.grouped_mm` failing on XPU with zero-size inputs, as when no tokens are routed to any expert in MoE ([#205611](https://github.com/pytorch/pytorch/pull/205611))
- Fix int4 weight-only matmul with non-contiguous inputs ([#201722](https://github.com/pytorch/pytorch/pull/201722))
- Fix NaNs and `DEVICE_LOST` errors after `torch.xpu.empty_cache()` on Windows with pre-Battlemage GPUs such as Arc A770M ([#202188](https://github.com/pytorch/pytorch/pull/202188))
- Fix `import torch` failing with `DLL load failed` in Windows venvs with XPU wheels ([#205808](https://github.com/pytorch/pytorch/pull/205808))
- Fix `cpp_extension` SYCL builds with open-source DPC++ ([#203068](https://github.com/pytorch/pytorch/pull/203068))
- Fix `torch.xpu.device_count()` ignoring `ONEAPI_DEVICE_SELECTOR` before XPU initialization, which made `init_process_group()` pick an XCCL backend that then failed to initialize ([#202844](https://github.com/pytorch/pytorch/pull/202844))
- Fix XPU synchronization events in profiler traces showing as "404: Not found" ([#207266](https://github.com/pytorch/pytorch/pull/207266))

### performance
- Speed up FFT, LayerNorm, BatchNorm, reductions, foreach ops and RNG ([#200708](https://github.com/pytorch/pytorch/pull/200708), [#204228](https://github.com/pytorch/pytorch/pull/204228), [#205300](https://github.com/pytorch/pytorch/pull/205300), [#206469](https://github.com/pytorch/pytorch/pull/206469))
- Reduce Inductor static launcher host overhead and submit kernels without events ([#200891](https://github.com/pytorch/pytorch/pull/200891), [#204059](https://github.com/pytorch/pytorch/pull/204059))
- Add persistent and non-persistent BF16/FP16 Triton `mm` templates as Inductor GEMM autotuning candidates on XPU, targeting large-M prefill and small-M decode ([#200893](https://github.com/pytorch/pytorch/pull/200893))

### docs
- List Nova Lake S as validated hardware in the Intel GPU guide ([#206773](https://github.com/pytorch/pytorch/pull/206773), [#208403](https://github.com/pytorch/pytorch/pull/208403))

### devs
- Add `c10::xpu::register_host_memory` and `unregister_host_memory` to pin and unpin existing host memory ([#195819](https://github.com/pytorch/pytorch/pull/195819))
- Add `c10::xpu::memcpy_and_sync` ([#206217](https://github.com/pytorch/pytorch/pull/206217))
- Require the oneAPI DPC++/C++ Compiler 2026.1.1 or newer to build with XPU support ([#206254](https://github.com/pytorch/pytorch/pull/206254))
- Silence IPC deprecation warnings when building with oneAPI 2026.2 ([#202208](https://github.com/pytorch/pytorch/pull/202208))
- Upgrade oneDNN to v3.14 ([#202196](https://github.com/pytorch/pytorch/pull/202196))
- Build and test XPU with Intel oneAPI Deep Learning Essentials 2026.2 and Intel OMIX 0.5, up from 2026.1 and 0.4.1 ([#202396](https://github.com/pytorch/pytorch/pull/202396))
- Remove the unused `torch::sycl` CMake target; use `torch::xpurt` ([#195312](https://github.com/pytorch/pytorch/pull/195312))
### not user facing
- Shorten the XPU telemetry sampling interval to 100 ms; not listed after the XPU owners' review ([#198401](https://github.com/pytorch/pytorch/pull/198401))
- Fix the Inductor static launcher leaking every loaded XPU kernel; not listed after the XPU owners' review ([#200890](https://github.com/pytorch/pytorch/pull/200890))
- Check the shared local memory limit in the Inductor static launcher on XPU; not listed after the XPU owners' review ([#201824](https://github.com/pytorch/pytorch/pull/201824))
- Make `test_cuda_multigpu.py` device-generic and run it on XPU; not listed after the XPU owners' review ([#197241](https://github.com/pytorch/pytorch/pull/197241))
- Raise the usable memory fraction on Linux discrete GPUs with newer drivers; not listed after the XPU owners' review ([#202689](https://github.com/pytorch/pytorch/pull/202689))
- Run the C++ profiler tests on XPU; not listed after the XPU owners' review ([#201545](https://github.com/pytorch/pytorch/pull/201545))
- Check that both events are on the same device in XPU `elapsed_time`; not listed after the XPU owners' review ([#203160](https://github.com/pytorch/pytorch/pull/203160))
- Enable IPC only on XPU devices that support physical-memory IPC; not listed after the XPU owners' review ([#204026](https://github.com/pytorch/pytorch/pull/204026))
- Use the PyTorch device index as the XPU DLPack `device_id`; not listed after the XPU owners' review ([#203552](https://github.com/pytorch/pytorch/pull/203552))
- Register `triangular_solve.out` on XPU and enable its skipped tests; not listed after the XPU owners' review ([#198639](https://github.com/pytorch/pytorch/pull/198639))
- Fix `at::from_blob` on pinned host memory on XPU; not listed after the XPU owners' review ([#206921](https://github.com/pytorch/pytorch/pull/206921))
### security
