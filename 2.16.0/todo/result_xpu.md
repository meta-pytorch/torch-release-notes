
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
- Rename the XPU device property `..._tensor_float32` to `..._tf32` ([#202189](https://github.com/pytorch/pytorch/pull/202189))

  The old name queried a nonexistent OpenCL extension and was always `False`; the new one reports real tf32 DPAS support, also in `get_device_capability()`. The old name raises `AttributeError`.

  ```python
  >>> p = torch.xpu.get_device_properties(0)
  >>> p.has_subgroup_matrix_multiply_accumulate_tensor_float32  # 2.15
  False
  >>> p.has_subgroup_matrix_multiply_accumulate_tf32  # 2.16
  True
  ```
  <!-- REVIEW: Not run (needs an XPU device). -->
### deprecation
- Deprecate C++ `at::xpu::getGlobalIdxFromDevice` and `XPUHooksInterface::getGlobalIdxFromDevice`, to be removed in 2.18 ([#204022](https://github.com/pytorch/pytorch/pull/204022))

  The XPU device index now equals the SYCL index within the platform. Calls warn at compile time (`... is deprecated since 2.16`); use the device index directly.

  ```cpp
  auto idx = at::xpu::getGlobalIdxFromDevice(device_index);  // 2.15
  auto idx = device_index;  // 2.16
  ```
### new features
- Support `scaled_dot_product_attention` training with oneDNN forward and backward kernels ([#162454](https://github.com/pytorch/pytorch/pull/162454))
- Add oneDNN-backed `F.grouped_mm` and `F.scaled_grouped_mm` for 2D x 3D inputs on Intel XPU ([#195427](https://github.com/pytorch/pytorch/pull/195427), [#195428](https://github.com/pytorch/pytorch/pull/195428))
### improvements
- Support IPC for `torch.Event(interprocess=True)` and expandable-segment memory ([#193165](https://github.com/pytorch/pytorch/pull/193165), [#201169](https://github.com/pytorch/pytorch/pull/201169), [#201041](https://github.com/pytorch/pytorch/pull/201041))
- Support fp32 scales with bf16/fp16 inputs in int4 weight-only matmul and `float8_e8m0fnu` blockwise scales in `torch._scaled_mm` ([#194692](https://github.com/pytorch/pytorch/pull/194692), [#195565](https://github.com/pytorch/pytorch/pull/195565))
- Support `zero_()` for bit and float4 dtypes, `sspaddmm.out`, `torch.hash_tensor(out=)` and unsigned `_foreach_copy_` ([#202337](https://github.com/pytorch/pytorch/pull/202337), [#200708](https://github.com/pytorch/pytorch/pull/200708), [#204393](https://github.com/pytorch/pytorch/pull/204393), [#204228](https://github.com/pytorch/pytorch/pull/204228))
- Use the PyTorch device index as the DLPack `device_id`, as CUDA does ([#203552](https://github.com/pytorch/pytorch/pull/203552))
  <!-- REVIEW: device_id changes on multi-platform hosts; bc breaking? -->
- Record peer-to-peer copies in profiler traces ([#198861](https://github.com/pytorch/pytorch/pull/198861))
- Raise usable memory on Linux discrete GPUs to 98% with newer drivers ([#202689](https://github.com/pytorch/pytorch/pull/202689))
- Shorten `torch.xpu.utilization`, `power_draw` and `memory_usage` sampling to 100 ms ([#198401](https://github.com/pytorch/pytorch/pull/198401))
- Upgrade oneDNN to v3.14, and add Nova Lake S and Crescent Island to the default AOT targets ([#202196](https://github.com/pytorch/pytorch/pull/202196), [#205300](https://github.com/pytorch/pytorch/pull/205300), [#206469](https://github.com/pytorch/pytorch/pull/206469))
- Enable `_flash_attention_forward` and `_flash_attention_backward` on XPU, so the SDPA flash attention backend works on Intel GPUs ([#181559](https://github.com/pytorch/pytorch/pull/181559))
- Support `torch.histogramdd` on XPU ([#205645](https://github.com/pytorch/pytorch/pull/205645))
### bug fixes
- Fix telemetry APIs reading another device, `mem_get_info` over-reporting free memory, and a `device_count()` race ([#198337](https://github.com/pytorch/pytorch/pull/198337), [#198369](https://github.com/pytorch/pytorch/pull/198369), [#198400](https://github.com/pytorch/pytorch/pull/198400), [#204780](https://github.com/pytorch/pytorch/pull/204780), [#205104](https://github.com/pytorch/pytorch/pull/205104), [#203563](https://github.com/pytorch/pytorch/pull/203563))
- Fix low/high-priority stream errors, concurrent graph captures sharing RNG offsets, nested `use_mem_pool()`, and cross-device `Event.elapsed_time` ([#204552](https://github.com/pytorch/pytorch/pull/204552), [#204563](https://github.com/pytorch/pytorch/pull/204563), [#190988](https://github.com/pytorch/pytorch/pull/190988), [#201820](https://github.com/pytorch/pytorch/pull/201820), [#203160](https://github.com/pytorch/pytorch/pull/203160))
- Fix spurious OOMs with `expandable_segments:True` on some GPUs ([#204026](https://github.com/pytorch/pytorch/pull/204026))
- Fix `FakeTensorMode` without an XPU device, `at::from_blob` on pinned memory and `torch.from_dlpack(x, device=x.device)` ([#204255](https://github.com/pytorch/pytorch/pull/204255), [#206921](https://github.com/pytorch/pytorch/pull/206921), [#178768](https://github.com/pytorch/pytorch/pull/178768))
- Fix NaNs in SDPA, FlexAttention backward with mixed dtypes under autocast, and `grouped_mm` with empty groups ([#204773](https://github.com/pytorch/pytorch/pull/204773), [#200594](https://github.com/pytorch/pytorch/pull/200594), [#205611](https://github.com/pytorch/pytorch/pull/205611))
- Fix int4 weight-only matmul with non-contiguous inputs, sparse COO `mul`, fp16 `layer_norm` backward overflow, and CSR and `triangular_solve` `out=` ([#201722](https://github.com/pytorch/pytorch/pull/201722), [#205300](https://github.com/pytorch/pytorch/pull/205300), [#206469](https://github.com/pytorch/pytorch/pull/206469), [#198639](https://github.com/pytorch/pytorch/pull/198639))
- Fix Inductor's static launcher leaking kernels and hanging on kernels exceeding shared local memory ([#200890](https://github.com/pytorch/pytorch/pull/200890), [#201824](https://github.com/pytorch/pytorch/pull/201824))
- Fix NaNs and `DEVICE_LOST` on pre-Battlemage GPUs and `DLL load failed` in venvs on Windows ([#202188](https://github.com/pytorch/pytorch/pull/202188), [#205808](https://github.com/pytorch/pytorch/pull/205808))
- Fix `cpp_extension` SYCL builds with open-source DPC++ ([#203068](https://github.com/pytorch/pytorch/pull/203068))
- Fix `torch.xpu.device_count()` ignoring `ONEAPI_DEVICE_SELECTOR` before XPU initialization, which made `init_process_group()` pick an XCCL backend that then failed to initialize ([#202844](https://github.com/pytorch/pytorch/pull/202844))
- Fix XPU synchronization events in profiler traces showing as "404: Not found" ([#207266](https://github.com/pytorch/pytorch/pull/207266))
### performance
- Speed up FFT, LayerNorm, BatchNorm, reductions, foreach ops and RNG ([#200708](https://github.com/pytorch/pytorch/pull/200708), [#204228](https://github.com/pytorch/pytorch/pull/204228), [#205300](https://github.com/pytorch/pytorch/pull/205300), [#206469](https://github.com/pytorch/pytorch/pull/206469))
- Reduce Inductor static launcher overhead (`TORCHINDUCTOR_XPU_EVENTLESS_SUBMIT=0` opts out) ([#200891](https://github.com/pytorch/pytorch/pull/200891), [#204059](https://github.com/pytorch/pytorch/pull/204059))
### docs
- List Nova Lake S as validated hardware in the Intel GPU guide ([#206773](https://github.com/pytorch/pytorch/pull/206773))
- Make installing the Intel GPU driver and then `pip install` the primary path in the Intel GPU Getting Started guide ([#206706](https://github.com/pytorch/pytorch/pull/206706))
### devs
- Add `c10::xpu::register_host_memory`, `unregister_host_memory` and `memcpy_and_sync` ([#195819](https://github.com/pytorch/pytorch/pull/195819), [#206217](https://github.com/pytorch/pytorch/pull/206217))
- Require oneAPI DPC++/C++ 2026.1+ to build; silence IPC deprecation warnings with 2026.2 ([#206254](https://github.com/pytorch/pytorch/pull/206254), [#202208](https://github.com/pytorch/pytorch/pull/202208))
  <!-- REVIEW: 2026.1.0 or 2026.1.1 (XPUGraph needed 2026.1.1)? -->
- Remove the unused `torch::sycl` CMake target; use `torch::xpurt` ([#195312](https://github.com/pytorch/pytorch/pull/195312))
### not user facing
- Make `test/functorch/test_ops.py` device-generic and run it on XPU ([#193412](https://github.com/pytorch/pytorch/pull/193412))
- Make `test_cuda_multigpu.py` device-generic (renamed `test_multigpu.py`) and run it on XPU ([#197241](https://github.com/pytorch/pytorch/pull/197241))
- Run the Kineto C++ profiler tests on XPU ([#201545](https://github.com/pytorch/pytorch/pull/201545))
### security
