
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## inductor (aoti)
### bc breaking
- The C++ `AOTIModelContainerRunner` constant-management methods now throw `c10::Error` carrying the model's error message instead of `std::runtime_error` ([#202231](https://github.com/pytorch/pytorch/pull/202231))

  This affects C++ code that calls `extract_constants_map`, `update_constant_buffer`, `update_constant_buffer_from_cpu`, `update_constant_buffer_from_blob`, `update_inactive_constant_buffer`, `run_const_fold`, `swap_constant_buffer` or `free_inactive_constant_buffer` and catches `std::runtime_error`: those errors are no longer caught. The message now states the cause (for example, `Cannot find constants ...`) instead of `API call failed at ...`. `c10::Error` derives from `std::exception`, so catch `std::exception` or `c10::Error` instead. Python callers still get `RuntimeError`.

  Version 2.15:
  ```cpp
  try {
    runner->update_constant_buffer_from_cpu(missing_map, false, true);
  } catch (const std::runtime_error& e) {
    // e.what() contains "API call failed at ..."
  }
  ```

  Version 2.16:
  ```cpp
  try {
    runner->update_constant_buffer_from_cpu(missing_map, false, true);
  } catch (const std::exception& e) {
    // e.what() contains "Cannot find constants ..."
  }
  ```
  <!-- REVIEW: C++ and CUDA-only, so the example comes from the PR's updated test and was not run; confirm it merits a BC entry (#202231 is also listed under new features on purpose). -->
### deprecation
### new features
- Run AOTInductor models as CUDA graphs ([#202227](https://github.com/pytorch/pytorch/pull/202227), [#202228](https://github.com/pytorch/pytorch/pull/202228), [#202229](https://github.com/pytorch/pytorch/pull/202229), [#202231](https://github.com/pytorch/pytorch/pull/202231), [#203116](https://github.com/pytorch/pytorch/pull/203116))

  Compile with `inductor_configs={"aot_inductor.cudagraphs": True}`, then call `run_with_lazy_cuda_graphs` on the model returned by `torch._inductor.aoti_load_package` (or on `AOTIModelPackageLoader` in C++, or through the new C API `AOTInductorModelContainerRunWithLazyCudaGraphs`). The runtime runs each new input layout eagerly once, captures it on the next call and replays it after that, which cuts kernel-launch overhead. Each model instance keeps up to `AOTI_RUNTIME_CUDA_GRAPH_MAX_GRAPHS` graphs (default 8). The compile fails, with the reason and source location, if the model cannot be captured safely: CPU ops, host syncs, side streams, `torch.cond`/`while_loop`, input mutation, data-dependent shapes or random numbers. ROCm is not supported yet. Once a graph is captured, the active constants cannot change.

  ```python
  package_path = torch._inductor.aoti_compile_and_package(
      torch.export.export(model, example_inputs),
      inductor_configs={"aot_inductor.cudagraphs": True},
  )
  compiled = torch._inductor.aoti_load_package(package_path)
  out = compiled.run_with_lazy_cuda_graphs(*example_inputs)
  ```
- Load and run AOTInductor packages on PrivateUse1 (out-of-tree) devices; the model runtime reuses the backend's eager-mode allocation, copy and synchronization ([#204396](https://github.com/pytorch/pytorch/pull/204396))
- Support 2D x 3D inputs to `torch.nn.functional.grouped_mm` and `torch.nn.functional.scaled_grouped_mm` on Intel XPU through oneDNN ([#195428](https://github.com/pytorch/pytorch/pull/195428))
  <!-- REVIEW: label release notes: inductor (aoti); REVIEW: the change is an XPU eager op registration, so result_xpu.md may fit better -->
- Add `torch::stable::add` to the stable ABI, available when targeting PyTorch 2.16 ([#196762](https://github.com/pytorch/pytorch/pull/196762))
  <!-- REVIEW: 2.15 placed stable-ABI additions such as torch::stable::sort under C++ Frontend. Consider moving this to cpp_frontend. -->
### improvements
- Support `torch.bmm` with `out_dtype` (for example, fp16 or bf16 inputs with an fp32 output) in AOTInductor and the C++ wrapper on CUDA and XPU ([#202979](https://github.com/pytorch/pytorch/pull/202979))
- Enable `_flash_attention_forward` and `_flash_attention_backward` on XPU, so the SDPA flash attention backend works on Intel GPUs ([#181559](https://github.com/pytorch/pytorch/pull/181559))
- Add an optional `grad_logsumexp` input to `aten::_flash_attention_backward`, so a loss that uses the logsumexp returned by flash attention gets its gradient with the FA4 backend; FA2, FA3, ROCm and XPU raise `NotImplementedError` when it is set ([#206398](https://github.com/pytorch/pytorch/pull/206398))
  <!-- REVIEW: label `release notes: inductor (aoti)`; REVIEW: the op is private, check whether a public API such as varlen attention exposes this in 2.16 or move it to not user facing -->
- Make generated AOT and AOTInductor repros report system info for the actual accelerator (XPU or PrivateUse1) instead of CUDA, and stop `aot_graph_input_parser` defaulting to `device="cuda"` ([#196210](https://github.com/pytorch/pytorch/pull/196210))
- Support `aot_inductor.weight_use_caching_allocator` on XPU, so AOTInductor constants go through the XPU caching allocator ([#201813](https://github.com/pytorch/pytorch/pull/201813))
- Support ops that return tensor lists in `cpp_wrapper` and AOTInductor through native boxed dispatch ([#202687](https://github.com/pytorch/pytorch/pull/202687))
- Support pointwise and reduction tiling over more than three dimensions with `torch._inductor.config.triton.max_tiles > 3` (default unchanged) ([#204324](https://github.com/pytorch/pytorch/pull/204324))
- Support `torch.histogramdd` on XPU ([#205645](https://github.com/pytorch/pytorch/pull/205645))
- Record runtime-only GEMMs and dynamic-shape wildcard entries in TunableOp tuning results for AOTInductor models ([#199089](https://github.com/pytorch/pytorch/pull/199089))
### bug fixes
- Fix wrong results with `aot_inductor.use_runtime_constant_folding=True` when a folded constant is a non-contiguous view of a weight ([#199817](https://github.com/pytorch/pytorch/pull/199817))
- Fix crashes or silently wrong weights after a failed constant fold of the inactive constant buffer, for example when it runs out of memory ([#202479](https://github.com/pytorch/pytorch/pull/202479))
- Fix `swap_constant_buffer` and active-buffer constant folding stalling indefinitely while concurrent `run()` calls keep arriving ([#201827](https://github.com/pytorch/pytorch/pull/201827))
- Fix heap corruption when several threads load AOTInductor packages concurrently ([#201261](https://github.com/pytorch/pytorch/pull/201261))
- Fix AOTInductor compiles failing with a device-side assert, and leaving the GPU unusable, when compile-time autotuning launched a kernel with a bounds check or assert on made-up inputs. Such kernels now keep their first config; Inductor logs a warning and suggests `triton.autotune_at_compile_time=False` to tune them on real inputs ([#202931](https://github.com/pytorch/pytorch/pull/202931))
- Fix `Precomputed grid not found` errors when a Triton kernel with a precomputed grid exceeds shared memory and is retried with pipelining disabled ([#203016](https://github.com/pytorch/pytorch/pull/203016))
- Fix a segfault in AOTInductor `while_loop` models that capture a view of an input in the condition and body ([#205730](https://github.com/pytorch/pytorch/pull/205730))
- Fix `multiple definition of __<kernel>_start` link errors with `aot_inductor.embed_kernel_binary=True` when two kernels compile to the same binary ([#205876](https://github.com/pytorch/pytorch/pull/205876))
- Fix `torch._inductor.aoti_load_package` leaving the extracted package in the temp directory on every load on Windows ([#205829](https://github.com/pytorch/pytorch/pull/205829))
- Fix stable ABI and C shim view ops (such as `torch::stable::narrow` and `set_.source_Tensor`) returning a view of a copy, instead of the input, for tensors with the conjugate or negative bit set. `view.dtype` now rejects conjugate or negative inputs and `view_as_real` rejects conjugate inputs, as in eager mode ([#202917](https://github.com/pytorch/pytorch/pull/202917), [#202921](https://github.com/pytorch/pytorch/pull/202921))
- Fix an AOTInductor assertion in `generate_launch_kernel` when one process compiles several models that share a Triton kernel name ([#199627](https://github.com/pytorch/pytorch/pull/199627))
- Fix AOTInductor C++ wrapper compile errors (`requested alignment is less than minimum alignment of 128`) for user-defined Triton kernels with host TMA descriptors under CUDA 13 headers ([#200323](https://github.com/pytorch/pytorch/pull/200323))
- Fix AOTInductor C++ wrapper compile errors from a missing `CACHE_TORCH_DEVICE` declaration when Triton kernels use tensor descriptors and need scratch memory ([#187573](https://github.com/pytorch/pytorch/pull/187573))
- Fix a device memory leak on every forward in AOTInductor GPU fallback kernels that take reinterpreted views ([#201267](https://github.com/pytorch/pytorch/pull/201267))
- Stop AOTInductor libraries on Linux from depending on `libgomp.so.1` when they call no OpenMP function, so they load without torch on systems lacking libgomp ([#202902](https://github.com/pytorch/pytorch/pull/202902))
- Fix AOTInductor lazy-autotune compiles reusing a stale JIT wrapper when the same model is compiled twice in one process ([#203025](https://github.com/pytorch/pytorch/pull/203025))
- Allow AOTInductor wrapper `.so` files to be unloaded with `dlclose()` while calling threads are still alive ([#204491](https://github.com/pytorch/pytorch/pull/204491))
- Support custom ops that return `Tensor[]?` in `cpp_wrapper` ([#204264](https://github.com/pytorch/pytorch/pull/204264))
- Fix split scans (such as a long-row `cumsum`) failing to compile in Triton with int64 indexing ([#206669](https://github.com/pytorch/pytorch/pull/206669))
- Fix AOTInductor models built with `aot_inductor.use_consts_asm_build=False` failing to load on macOS with `symbol not found in flat namespace '__binary_constants_bin_start'` ([#201698](https://github.com/pytorch/pytorch/pull/201698))
### performance
- Prefer shared memory to L1 for Triton kernels that use more than 48 KB of shared memory in AOTInductor and the C++ wrapper, as `torch.compile` already does; such kernels ran 15-30% slower on some GPUs ([#201488](https://github.com/pytorch/pytorch/pull/201488))
- Reduce peak memory in AOTInductor and the C++ wrapper by freeing unused fallback kernel outputs, such as SDPA's logsumexp, right after the call ([#202963](https://github.com/pytorch/pytorch/pull/202963))
- Speed up AOTInductor model loading on ROCm, from tens of seconds to under a second on MI300X, by copying constants through pinned staging buffers by default; set `AOTI_COPY_USE_PINNED_ASYNC=0` to turn it off ([#204193](https://github.com/pytorch/pytorch/pull/204193))
- Build host-side TMA descriptors for GEMM templates in the C++ wrapper, including dynamic sizes, instead of on the device ([#202712](https://github.com/pytorch/pytorch/pull/202712))
  <!-- REVIEW: label release notes: inductor (aoti); description cites only TLX templates, so check that OSS templates benefit -->
### docs
### devs
- Read the target device from the wrapper instead of hardcoding `"mps"` in the MPS C++ wrapper, so out-of-tree backends can subclass it ([#196250](https://github.com/pytorch/pytorch/pull/196250))
- Rename Inductor's Z tiling axis to `z0_` and `ZBLOCK` to `Z0_BLOCK`; out-of-tree backends must update `size_hints["z"]`, `znumel` and `ZBLOCK` references ([#204273](https://github.com/pytorch/pytorch/pull/204273))
- Map PrivateUse1 devices to generic AOTInductor and `cpp_wrapper` headers ([#205501](https://github.com/pytorch/pytorch/pull/205501))
- Let backends declare their ATen C shim table for AOTInductor through `DeviceOpOverrides.get_aten_c_shim_ops()` ([#204397](https://github.com/pytorch/pytorch/pull/204397))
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
