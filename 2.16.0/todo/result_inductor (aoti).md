
# Release notes worksheet: inductor (aoti)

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

## inductor (aoti)
### bc breaking
- The C++ `AOTIModelContainerRunner` constant-management methods now throw `c10::Error` instead of `std::runtime_error` ([#202231](https://github.com/pytorch/pytorch/pull/202231))

  C++ code that catches `std::runtime_error` from methods such as `update_constant_buffer_from_cpu` or `swap_constant_buffer` misses these errors; catch `std::exception` or `c10::Error`. Messages now state the cause. Python still raises `RuntimeError`.

  Version 2.15:
  ```cpp
  try {
    runner->update_constant_buffer_from_cpu(missing_map, false, true);
  } catch (const std::runtime_error& e) {
    // e.what(): "... API call failed at ..."
  }
  ```

  Version 2.16:
  ```cpp
  try {
    runner->update_constant_buffer_from_cpu(missing_map, false, true);
  } catch (const std::exception& e) {
    // e.what(): "Cannot find constants ... in constants_map!"
  }
  ```
### deprecation
### new features
- Run AOTInductor models as CUDA graphs: compile with `inductor_configs={"aot_inductor.cudagraphs": True}`, then call `run_with_lazy_cuda_graphs` on the loaded model (also in C++ and the C API). Each new input shape runs eagerly once, then is captured and replayed; models unsafe to capture fail to compile with the reason ([#202229](https://github.com/pytorch/pytorch/pull/202229), [#202231](https://github.com/pytorch/pytorch/pull/202231), [#202228](https://github.com/pytorch/pytorch/pull/202228), [#202227](https://github.com/pytorch/pytorch/pull/202227), [#203116](https://github.com/pytorch/pytorch/pull/203116))
- Load and run AOTInductor packages on PrivateUse1 (out-of-tree) devices ([#204396](https://github.com/pytorch/pytorch/pull/204396))
### improvements
- Support `torch.bmm` with `out_dtype` and ops that return tensor lists in AOTInductor and `cpp_wrapper` ([#202979](https://github.com/pytorch/pytorch/pull/202979), [#202687](https://github.com/pytorch/pytorch/pull/202687))
- Support `aot_inductor.weight_use_caching_allocator` on XPU ([#201813](https://github.com/pytorch/pytorch/pull/201813))
- Report the actual accelerator, not CUDA, in generated AOT repros ([#196210](https://github.com/pytorch/pytorch/pull/196210))
- Record runtime-only GEMMs and dynamic-shape entries in TunableOp results for AOTInductor models ([#199089](https://github.com/pytorch/pytorch/pull/199089))
### bug fixes
- Fix wrong results from constant folding of non-contiguous views, bad weights after a failed fold, and `swap_constant_buffer` stalls ([#199817](https://github.com/pytorch/pytorch/pull/199817), [#202479](https://github.com/pytorch/pytorch/pull/202479), [#201827](https://github.com/pytorch/pytorch/pull/201827))
- Fix runtime heap corruption on concurrent loads, a `while_loop` segfault, a fallback-kernel memory leak, and `dlclose()` with live threads ([#201261](https://github.com/pytorch/pytorch/pull/201261), [#205730](https://github.com/pytorch/pytorch/pull/205730), [#201267](https://github.com/pytorch/pytorch/pull/201267), [#204491](https://github.com/pytorch/pytorch/pull/204491))
- Fix AOTInductor compile failures from device-side asserts during autotuning, `Precomputed grid not found`, shared kernel names and stale lazy-autotune wrappers ([#202931](https://github.com/pytorch/pytorch/pull/202931), [#203016](https://github.com/pytorch/pytorch/pull/203016), [#199627](https://github.com/pytorch/pytorch/pull/199627), [#203025](https://github.com/pytorch/pytorch/pull/203025))
- Fix C++ wrapper build errors with TMA descriptors on CUDA 13, descriptor scratch memory, `embed_kernel_binary=True`, and custom ops returning `Tensor[]?` ([#200323](https://github.com/pytorch/pytorch/pull/200323), [#187573](https://github.com/pytorch/pytorch/pull/187573), [#205876](https://github.com/pytorch/pytorch/pull/205876), [#204264](https://github.com/pytorch/pytorch/pull/204264))
- Fix stable ABI view ops returning a copy for tensors with the conjugate or negative bit set ([#202917](https://github.com/pytorch/pytorch/pull/202917), [#202921](https://github.com/pytorch/pytorch/pull/202921))
- Fix AOTInductor loading on macOS, temp-dir leaks on Windows, and a needless `libgomp` dependency on Linux ([#201698](https://github.com/pytorch/pytorch/pull/201698), [#205829](https://github.com/pytorch/pytorch/pull/205829), [#202902](https://github.com/pytorch/pytorch/pull/202902))
### performance
- Speed up AOTInductor model loading on ROCm with pinned staging buffers ([#204193](https://github.com/pytorch/pytorch/pull/204193))
- Cut AOTInductor and C++ wrapper peak memory and kernel time: free unused fallback outputs early, prefer shared memory for large Triton kernels, build GEMM TMA descriptors on the host ([#202963](https://github.com/pytorch/pytorch/pull/202963), [#201488](https://github.com/pytorch/pytorch/pull/201488), [#202712](https://github.com/pytorch/pytorch/pull/202712))
  <!-- REVIEW: #202712 cites only TLX templates; confirm OSS templates benefit -->
### docs
### devs
- Let out-of-tree backends reuse AOTInductor and `cpp_wrapper` codegen: generic PrivateUse1 headers, `DeviceOpOverrides.get_aten_c_shim_ops()`, and a device-agnostic MPS wrapper ([#205501](https://github.com/pytorch/pytorch/pull/205501), [#204397](https://github.com/pytorch/pytorch/pull/204397), [#196250](https://github.com/pytorch/pytorch/pull/196250))
### not user facing
- Refactor the AOTInductor model pool and container ([#201507](https://github.com/pytorch/pytorch/pull/201507), [#201508](https://github.com/pytorch/pytorch/pull/201508), [#201684](https://github.com/pytorch/pytorch/pull/201684), [#202055](https://github.com/pytorch/pytorch/pull/202055), [#202230](https://github.com/pytorch/pytorch/pull/202230), [#205305](https://github.com/pytorch/pytorch/pull/205305))
- Run the primary model in `run_single_threaded()` instead of reading the pool's available list without a lock ([#205303](https://github.com/pytorch/pytorch/pull/205303))
- Reuse the most recently finished model instance first on aarch64, as on other platforms ([#205304](https://github.com/pytorch/pytorch/pull/205304))
- Add the MTIA device type to the AOTInductor C shim and C++ wrapper codegen; runtime support is follow-up work ([#203061](https://github.com/pytorch/pytorch/pull/203061))
- Add codegen for module-level Triton kernel definitions, switched off, and keep source strings under `cpp_wrapper` and `fx_wrapper` ([#200490](https://github.com/pytorch/pytorch/pull/200490), [#200498](https://github.com/pytorch/pytorch/pull/200498))
- Code cleanups with no behavior change ([#201959](https://github.com/pytorch/pytorch/pull/201959), [#203864](https://github.com/pytorch/pytorch/pull/203864))
- Test-only changes ([#192339](https://github.com/pytorch/pytorch/pull/192339), [#201783](https://github.com/pytorch/pytorch/pull/201783), [#204536](https://github.com/pytorch/pytorch/pull/204536))
- Generalize Inductor's tiled-axis handling beyond three axes with no behavior change ([#204281](https://github.com/pytorch/pytorch/pull/204281))
- Add RAII wrappers for CUDA memory pools and CUDA graph capture to the AOTInductor runtime headers ([#203389](https://github.com/pytorch/pytorch/pull/203389))
- Make `test_aoti_inference` runnable from CI build artifacts so it collects tests again ([#201699](https://github.com/pytorch/pytorch/pull/201699))
### security
