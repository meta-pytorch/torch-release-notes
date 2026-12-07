
# Release notes worksheet: inductor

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

## inductor
### bc breaking
- Triton autotuning configs now include `Config.extra_options` in their identity, and non-JSON-serializable `extra_options` raise `TypeError` ([#201695](https://github.com/pytorch/pytorch/pull/201695))

  Inductor stored backend-specific `Config.extra_options` but left them out of config hashing, so configs that differed only in `extra_options` were deduplicated, and changing only those options could reuse a stale autotuning record. Non-JSON-encodable `extra_options` now fail when Inductor computes the config identity, including when autotune caching is disabled, rather than only when a tuning result is serialized. Mixed dictionary key types that cannot be sorted are also rejected; use string keys and JSON-serializable values. Configs with non-empty options get new autotune hashes, which invalidates their existing tuning records. Configs whose options are absent, `None` or empty keep their existing identities. The error reads `TypeError: Triton Config.extra_options cannot be serialized with sorted JSON keys. Use JSON-serializable values and string dictionary keys.`

  Version 2.15:
  ```python
  >>> from torch._inductor.runtime.runtime_utils import triton_config_to_hashable
  >>> cfg.extra_options = {"opt": object()}  # cfg is a triton.Config
  >>> triton_config_to_hashable(cfg)  # extra_options ignored
  ```

  Version 2.16:
  ```python
  >>> triton_config_to_hashable(cfg)
  TypeError: Triton Config.extra_options cannot be serialized with sorted JSON keys. Use JSON-serializable values and string dictionary keys.
  >>> cfg.extra_options = {"opt": 2}  # JSON-serializable values work
  ```
  <!-- REVIEW: The author marked this BC-breaking. Check that users can reach it (user triton.autotune configs or out-of-tree backends that set extra_options) and that it belongs in bc breaking rather than bug fixes. The example ran with a stand-in config object on CPU (no Triton installed), not through torch.compile. -->
- `torch.logcumsumexp` now rejects integer and bool inputs on every device and under `torch.compile` ([#197808](https://github.com/pytorch/pytorch/pull/197808))

  `logcumsumexp` is implemented only for floating-point and complex dtypes, but the check ran inside each backend kernel. On CUDA and XPU, 0-d and empty integer or bool inputs skipped the check and returned a meaningless result; they now raise `NotImplementedError`, as on CPU. The meta function had no dtype check either, so `torch.compile` traced integer inputs: on CPU it silently returned a 0-d input unchanged, and on CUDA it crashed in Triton compilation. Compiled code now fails while tracing with `TorchRuntimeError` (`logcumsumexp(): input dtype should be either floating point or complex. Got torch.int64 instead.`). To keep the old results, cast the input to a floating-point dtype first, e.g. `torch.logcumsumexp(x.float(), 0)`.

  Version 2.15:
  ```python
  >>> x = torch.tensor(3)
  >>> torch.compile(lambda t: torch.logcumsumexp(t, 0), fullgraph=True)(x)
  tensor(3)
  ```

  Version 2.16:
  ```python
  >>> x = torch.tensor(3)
  >>> torch.compile(lambda t: torch.logcumsumexp(t, 0), fullgraph=True)(x)
  torch._dynamo.exc.TorchRuntimeError: RuntimeError when making fake tensor call
    Explanation: Dynamo failed to run FX node with fake tensors: ... got RuntimeError('logcumsumexp(): input dtype should be either floating point or complex. Got torch.int64 instead.')
  >>> torch.logcumsumexp(x, 0)
  NotImplementedError: logcumsumexp(): input dtype should be either floating point or complex. Got Long instead.
  ```
  <!-- REVIEW: The CUDA/XPU eager change (0-d and empty integer inputs now raise) was not run (CPU-only machine); the examples above ran on CPU. The change also edits ATen, so the owner may prefer it under python_frontend. -->
### deprecation
- Deprecate the CUTLASS options under `torch._inductor.config.cuda` and `torch._inductor.config.xpu`; set them on `torch._inductor.config.cutlass` instead ([#204027](https://github.com/pytorch/pytorch/pull/204027))

  `config.cuda.<option>` and `config.xpu.<option>` used to be independent copies of the `config.cutlass` options. Setting one had no effect on code that read another; for example, `config.cutlass.cutlass_max_profiling_configs` was ignored on XPU. The copies are now deprecated aliases that read and write `config.cutlass`. Using one emits a `FutureWarning` such as `torch._inductor.config.cuda.cutlass_max_profiling_configs is deprecated and use cutlass.cutlass_max_profiling_configs instead. It will be removed in a future version of PyTorch.` On XPU builds, the default `cutlass.cutlass_dir` now points at `third_party/sycl-tla`.

  Version 2.15:
  ```python
  >>> torch._inductor.config.cuda.cutlass_max_profiling_configs = 2
  >>> torch._inductor.config.cutlass.cutlass_max_profiling_configs
  None
  ```

  Version 2.16:
  ```python
  >>> torch._inductor.config.cuda.cutlass_max_profiling_configs = 2
  FutureWarning: torch._inductor.config.cuda.cutlass_max_profiling_configs is deprecated and use cutlass.cutlass_max_profiling_configs instead. It will be removed in a future version of PyTorch.
  >>> torch._inductor.config.cutlass.cutlass_max_profiling_configs = 2  # use this instead
  ```
- Deprecate setting the `batch_linear_lhs` fusion in `torch._inductor.config.pre_grad_fusion_options`; it is now a post-grad fusion and belongs in `post_grad_fusion_options` ([#201951](https://github.com/pytorch/pytorch/pull/201951))

  `batch_linear_lhs` now runs after the joint graph is built, and Inductor lowering adds copies where a consumer needs a different layout. A `pre_grad_fusion_options` entry for it still works: Inductor forwards it to the post-grad pass and logs this warning once:
  `Fusion option batch_linear_lhs is post-grad; running it post grad. Move it from pre_grad_fusion_options to post_grad_fusion_options.`
  Move the entry to `post_grad_fusion_options`. In 2.15 that key raised `KeyError: 'batch_linear_lhs'`.

  Version 2.15:
  ```python
  import torch._inductor.config as config
  config.pre_grad_fusion_options = {"batch_linear_lhs": {}}
  ```

  Version 2.16:
  ```python
  import torch._inductor.config as config
  config.post_grad_fusion_options = {"batch_linear_lhs": {}}
  ```
  <!-- REVIEW: Checked on CPU. In 2.16 the old key logs the warning above (a logging warning, not a Python DeprecationWarning). In 2.15 the post-grad key raises KeyError and in 2.16 it compiles. The fusion did not fire on CPU in either version, so its effect was not observed. -->
### new features
- Add experimental FlyDSL FlexAttention forward and backward backends for ROCm gfx950, selected with `flex_attention(..., kernel_options={"BACKEND": "FLYDSL"})`; the forward covers BF16 MHA/GQA prefill and packed-GQA decode with causal, sliding-window, document and captured-buffer masks, and the default `"AUTO"` backend never selects FlyDSL ([#194309](https://github.com/pytorch/pytorch/pull/194309), [#193854](https://github.com/pytorch/pytorch/pull/193854))
### improvements
- Add `torch._inductor.config.max_autotune_gemm_min_sms` (`TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_MIN_SMS`) to lower the minimum SM count for max-autotune GEMM templates, so GPUs with few SMs such as Jetson can use them ([#201583](https://github.com/pytorch/pytorch/pull/201583))
- Add `torch.cuda.get_device_properties().xcc_count`, the number of XCCs (accelerator complex dies) on AMD Instinct GPUs; it is `None` on CUDA builds and before ROCm 7.0 ([#204837](https://github.com/pytorch/pytorch/pull/204837))
- Add FlyDSL MXFP8 grouped GEMM autotuning choices for `F.scaled_grouped_mm` on ROCm gfx950, including the 2D x 2D weight-gradient form with dynamic token counts ([#198845](https://github.com/pytorch/pytorch/pull/198845), [#196883](https://github.com/pytorch/pytorch/pull/196883))
- Add Triton as a decompose-K partial-BMM backend, enabled by adding `TRITON` to `torch._inductor.config.triton.decompose_k_bmm_backends` ([#195776](https://github.com/pytorch/pytorch/pull/195776))
- Support dynamic shapes in NVGEMM addmm, bmm, NVFP4/MXFP8 scaled mm and unscaled grouped GEMM ([#200458](https://github.com/pytorch/pytorch/pull/200458))
  <!-- REVIEW: The PR "restores" dynamic shapes; check whether 2.15.0 already supported them, in which case this entry may be unnecessary. -->
- Add `torch._inductor.config.avoid_modular_indexing` (`TORCHINDUCTOR_AVOID_MODULAR_INDEXING=1`) to keep load and store indices affine in the loop variables, for backends with restricted memory addressing ([#203527](https://github.com/pytorch/pytorch/pull/203527))
- Turn off Triton FMA contraction under deterministic mode and `batch_invariant`, and use explicit FMAs in Inductor's Triton helpers, so results no longer depend on the block size or `num_warps` that autotuning picks ([#204322](https://github.com/pytorch/pytorch/pull/204322))
- Match eager bitwise in `numerics="strict"` and `"strict_pointwise"` modes on NVIDIA GPUs for `sigmoid`, float-to-`uint8`/`int8`/`int16` casts, and `relu` (signed zero and NaN payloads) ([#199778](https://github.com/pytorch/pytorch/pull/199778), [#199788](https://github.com/pytorch/pytorch/pull/199788), [#199840](https://github.com/pytorch/pytorch/pull/199840))
- Add `module_fqns` and `weight_fqns` to each kernel in the provenance-tracking `kernel_information.json`, so kernel costs can be attributed to the module and weights they come from ([#204539](https://github.com/pytorch/pytorch/pull/204539))
- Always include the default persistent-reduction config in the max-autotune search, so max-autotune covers the default heuristic's choice ([#194887](https://github.com/pytorch/pytorch/pull/194887))
- Apply the efficient Conv-BN eval fusion to `conv1d`/`conv2d`/`conv3d` with string `padding` ([#206601](https://github.com/pytorch/pytorch/pull/206601))
- Use the target device's SM count in the flex decoding split-KV heuristic, and raise a clear error for devices without a registered device interface ([#196736](https://github.com/pytorch/pytorch/pull/196736))
- Define every Triton kernel in Inductor's generated Python wrapper as module-level code. Module-level kernels compile on the worker pool, including on FX graph cache hits and when the wrapper runs as a script. They also cover user-defined Triton kernels and work with `triton.unique_kernel_names=False`, `benchmark_kernel` and `benchmark_combo_kernel`, keep per-kernel autotune cache keys, and load correctly through `torch._inductor.load_from_python` and precompile artifacts. Generated wrappers also drop `AsyncCompile` when nothing needs compiling ([#200491](https://github.com/pytorch/pytorch/pull/200491), [#200492](https://github.com/pytorch/pytorch/pull/200492), [#200493](https://github.com/pytorch/pytorch/pull/200493), [#200494](https://github.com/pytorch/pytorch/pull/200494), [#200495](https://github.com/pytorch/pytorch/pull/200495), [#200496](https://github.com/pytorch/pytorch/pull/200496), [#200497](https://github.com/pytorch/pytorch/pull/200497), [#200499](https://github.com/pytorch/pytorch/pull/200499), [#200500](https://github.com/pytorch/pytorch/pull/200500), [#200501](https://github.com/pytorch/pytorch/pull/200501), [#200519](https://github.com/pytorch/pytorch/pull/200519), [#200520](https://github.com/pytorch/pytorch/pull/200520))
  <!-- REVIEW: These are follow-ups in the module-level kernels series; the PRs that add the feature and make it the default (#200490, #200502) are in another slice, so merge this entry with theirs. -->
- Let `torch.compiler.precompile` artifacts serve without compiling: `precompile.load` honors `precompile.no_compilation()` strictly, a capture freezes its Triton kernels (with the selected config and a static launcher) and its C++ kernel binaries into the cache, frozen C++ kernels are found after torch moves to a new install path, and kernels captured on one rank are found on every rank ([#198788](https://github.com/pytorch/pytorch/pull/198788), [#198952](https://github.com/pytorch/pytorch/pull/198952), [#198954](https://github.com/pytorch/pytorch/pull/198954), [#198955](https://github.com/pytorch/pytorch/pull/198955), [#202254](https://github.com/pytorch/pytorch/pull/202254))
- Add `torch._inductor.config.avoid_32bit_indexing_guards`, which gives dynamic sizes that cannot be proven to fit in int32 64-bit indexing instead of a `size <= INT32_MAX` guard, so one compiled variant serves every size ([#200811](https://github.com/pytorch/pytorch/pull/200811))
- Add `torch._inductor.config.triton.enable_fp_fusion` (`TORCHINDUCTOR_ENABLE_FP_FUSION=0`) to turn off Triton's FMA contraction, so results do not depend on the block size autotuning picks ([#202218](https://github.com/pytorch/pytorch/pull/202218))
- Cache FX graphs that contain `with_effects` when the wrapped op is cacheable, so graphs with ordered effectful custom ops no longer recompile from scratch on every run ([#200187](https://github.com/pytorch/pytorch/pull/200187))
- Lower jagged/padded-dense conversions (`_jagged_to_padded_dense_forward`, `_padded_dense_to_jagged_forward`) as fused pointwise kernels on any backend with the required backend features, not only CUDA; the C++ CPU backend now fuses `_jagged_to_padded_dense_forward`, and out-of-tree backends opt in by declaring `BackendFeature.INDIRECT_INDEXING` ([#197806](https://github.com/pytorch/pytorch/pull/197806))
- Support programmatic dependent launch (`triton.enable_pdl`) in the static Triton launcher ([#202126](https://github.com/pytorch/pytorch/pull/202126))
- Add the Radeon PRO W7900 and the "NVIDIA GB300 Max-Q" name to Inductor's device table, so roofline heuristics use datasheet values instead of rough estimates ([#198483](https://github.com/pytorch/pytorch/pull/198483), [#199952](https://github.com/pytorch/pytorch/pull/199952))
- Keep the Triton `mm` template in the default autotuning search on ROCm when decompose-K is enabled with `TORCHINDUCTOR_NUM_DECOMPOSE_K_SPLITS` ([#198621](https://github.com/pytorch/pytorch/pull/198621))
- Allow `combo_kernels`, `max_autotune_pointwise`, and `max_autotune_gemm` in the per-region Inductor config patches of the experimental `options` argument of `torch.compiler.nested_compile_region` ([#203530](https://github.com/pytorch/pytorch/pull/203530), [#205099](https://github.com/pytorch/pytorch/pull/205099))
- Include the Triton kernel name, along with the buffer name, in the NaN/Inf check failures emitted with `nan_asserts` enabled ([#204043](https://github.com/pytorch/pytorch/pull/204043))
- Add `torch._inductor.config.reorder_for_peak_memory_preserve_collective_order` (default `False`) to keep `reorder_for_peak_memory` from changing the order of collectives and waits, which can cause hangs ([#205256](https://github.com/pytorch/pytorch/pull/205256))
- Add `torch._inductor.config.reinplace_whenever_possible` to reinplace view scatters even when keeping the functional op looks better for fusion ([#205356](https://github.com/pytorch/pytorch/pull/205356))
- Add `torch._inductor.config.max_autotune_reduction` (`TORCHINDUCTOR_MAX_AUTOTUNE_REDUCTION`) to widen the autotuning search for reduction kernels separately from `max_autotune_pointwise`; the default `None` follows `max_autotune_pointwise` as before ([#205532](https://github.com/pytorch/pytorch/pull/205532))
- Make `backend="cudagraphs"` skip CUDA graphs for a graph with CPU nodes instead of failing at capture, and keep `torch._dynamo.override_cudagraphs(fwd=False)` from partitioning a graph it will not capture; with `cpp_wrapper`, `fx_wrapper`, or AOT compilation, `override_cudagraphs(fwd=True)` now logs a warning instead of enabling CUDA graphs ([#203410](https://github.com/pytorch/pytorch/pull/203410))
  <!-- REVIEW: Confirm the cpp_wrapper/fx_wrapper/AOT + override_cudagraphs(fwd=True) change is a fix rather than a behavior change that needs a bc breaking entry. -->
- Add `torch._inductor.config.cpp.extra_cflags` and `cpp.extra_ldflags` to pass extra flags to the C++ compile and link commands ([#205594](https://github.com/pytorch/pytorch/pull/205594))
- Add an Inductor lowering for `adaptive_avg_pool2d` backward ([#201075](https://github.com/pytorch/pytorch/pull/201075))
- Enable the B2B GEMM pass on any GPU device that registers Triton templates, not only CUDA and XPU ([#204568](https://github.com/pytorch/pytorch/pull/204568))
- Restore dynamic-shape support for dense `mm` in the NVGEMM (NVIDIA Universal GEMM) backend, checking each kernel's requirements with guards; `addmm` and `bmm` now decline kernels for views with misaligned storage offsets, and grids that exceed CUDA launch limits are rejected instead of failing at launch ([#206536](https://github.com/pytorch/pytorch/pull/206536))
  <!-- REVIEW: Confirm NVGEMM dynamic shapes were unavailable in 2.15 (the PR says a cutlass.operators migration dropped them), so this is an improvement over the last release; group with #200458 if that PR is in another slice. -->
- With `triton.autotune_at_compile_time`, record each Triton kernel's tuned config in the generated Python wrapper module (`KERNEL_CONFIGS`) so running the module standalone launches the same configs instead of re-tuning ([#200522](https://github.com/pytorch/pytorch/pull/200522))
- Make the `pad_mm` pass decide per operand device instead of assuming CUDA/XPU ([#196260](https://github.com/pytorch/pytorch/pull/196260))
- Inductor's default Python wrapper now defines each Triton kernel as a module-level `@triton.jit` function instead of an `async_compile.triton('''<source>''')` string, and emits only the preamble imports and bindings the module uses, so generated code (for example from `TORCH_LOGS=output_code`) is easier to read and edit; the C++ and FX wrappers keep the string form ([#200502](https://github.com/pytorch/pytorch/pull/200502), [#200518](https://github.com/pytorch/pytorch/pull/200518))
  <!-- REVIEW: tools or tests that scrape `async_compile.triton(` from generated code no longer find kernels there; decide whether this needs a BC-breaking note (not run: needs a GPU with Triton). -->
- Define Triton kernels as module-level Python functions in Inductor's generated Python wrapper by default, instead of `async_compile.triton('''...''')` source strings, so the output code is easier to read and edit ([#200502](https://github.com/pytorch/pytorch/pull/200502))
- Emit only the imports and module-level bindings that Inductor's generated Python wrapper actually uses, dropping about 30 unused preamble lines (for example `empty_strided_cuda` in CPU-only graphs) ([#200518](https://github.com/pytorch/pytorch/pull/200518))
- Support flex GEMM kernels on SM110 GPUs by using the SM100 code path ([#200432](https://github.com/pytorch/pytorch/pull/200432))
### bug fixes
- Fix several `addmm`/`baddbmm` issues under `torch.compile`: a NaN or inf bias leaked into the output when `beta=0`, the mem-bound `addmm` decomposition ignored non-default `alpha`/`beta`, fusing `add(inp, a @ b, alpha=...)` into `addmm` dropped `alpha`, and `addmm(..., out_dtype=...)` raised `LoweringException: TypeError: tuned_addmm() takes 3 positional arguments but 4 were given` ([#196600](https://github.com/pytorch/pytorch/pull/196600), [#196588](https://github.com/pytorch/pytorch/pull/196588), [#199811](https://github.com/pytorch/pytorch/pull/199811), [#200194](https://github.com/pytorch/pytorch/pull/200194))
- Fix wrong results in flex decoding with GQA when `BLOCK_M` is pinned through `kernel_options` or the default `BLOCK_M` exceeds the sparse Q block ([#201328](https://github.com/pytorch/pytorch/pull/201328), [#201329](https://github.com/pytorch/pytorch/pull/201329))
- Fix FlexAttention backward raising `NotImplementedError` for a `score_mod` with nested indexing (`table[idx][j]`) into a captured tensor that requires grad ([#185916](https://github.com/pytorch/pytorch/pull/185916))
- Fix misaligned-address faults in flex attention with `head_dim > 256` on SM 10.x GPUs by pruning the configs that miscompile ([#200725](https://github.com/pytorch/pytorch/pull/200725))
- Fix `NameError` when a compiled graph returns the result of an op that mutates its output under graph partition, for example a stateless RNG call under `mode="reduce-overhead"` ([#199171](https://github.com/pytorch/pytorch/pull/199171))
- Fix `mode="reduce-overhead"` returning a CUDA tensor for a CPU tensor the compiled function creates and returns ([#199007](https://github.com/pytorch/pytorch/pull/199007))
- Fix FLOP estimation specializing dynamic shapes on a size hint of 1, which could produce incorrect AOTInductor kernels ([#200809](https://github.com/pytorch/pytorch/pull/200809))
- Fix user `triton.autotune` kernels losing `reset_to_zero` and `restore_value` under `torch.compile`, which accumulated outputs across autotuning runs ([#200358](https://github.com/pytorch/pytorch/pull/200358))
- Use TF32 in CUDA Triton convolution templates whenever eager convolutions do, following `torch.backends.cudnn.conv.fp32_precision` ([#201774](https://github.com/pytorch/pytorch/pull/201774))
- Fix wrong results and out-of-bounds reads in ROCm CK rowwise FP8 `_scaled_mm` with an `[M, 1]` scale ([#202816](https://github.com/pytorch/pytorch/pull/202816))
- Fix `LoweringException: AssertionError: Expected device is not None` when compiling a `nested_compile_region` that takes no tensor inputs ([#201151](https://github.com/pytorch/pytorch/pull/201151))
- Fix illegal memory accesses in CuTeDSL grouped GEMM when a group is smaller than the packed tensors ([#206035](https://github.com/pytorch/pytorch/pull/206035))
- Fix silently wrong results from symbolic `torch.full` fill values that need a dtype conversion, and raise eager's overflow error for out-of-range fills ([#196571](https://github.com/pytorch/pytorch/pull/196571))
- Fix an assertion failure in CPU loop-range fusion ([#197155](https://github.com/pytorch/pytorch/pull/197155))
- Fix wrong results when a consumer of a view that aliases a buffer (such as `view(dtype)`) is computed after a mutation of that buffer ([#198104](https://github.com/pytorch/pytorch/pull/198104))
- Fix `KeyError` and potential wrong results in CPU outer-loop fusion when a mutation output is promoted to a local buffer ([#196639](https://github.com/pytorch/pytorch/pull/196639))
- Fix Triton floor division of the minimum integer by a negative divisor ([#198598](https://github.com/pytorch/pytorch/pull/198598))
- Fix C++ compilation failures with GCC 15 on aarch64 CPUs that have SME but not SVE2 (such as Apple M4) by passing an explicit `-march` instead of `-march=native` ([#200041](https://github.com/pytorch/pytorch/pull/200041))
- Fix silently wrong results with `triton.enable_pdl` when a kernel reads a buffer two launches after its writer and the kernel in between only stores ([#199445](https://github.com/pytorch/pytorch/pull/199445))
- Fix compiled `conv2d` backward returning channels-last `grad_input` strides that differ from eager under layout optimization ([#198120](https://github.com/pytorch/pytorch/pull/198120))
- Fix max-autotune benchmarking inputs for views rebased to a negative storage offset ([#200911](https://github.com/pytorch/pytorch/pull/200911))
- Reject Triton kernels that request more tensor memory (TMEM) than the GPU provides before the static launcher loads them ([#201773](https://github.com/pytorch/pytorch/pull/201773))
  <!-- REVIEW: The PR description gives only an internal link; check the user-visible symptom (launch failure on Blackwell?) and whether this is user-facing. -->
- Raise an error for out-of-domain inputs in the compiled `binary_cross_entropy`, as eager does ([#200512](https://github.com/pytorch/pytorch/pull/200512))
- Fix the Inductor FLOP counter reporting 0 FLOPs on Intel Data Center GPU Max (XPU) ([#197328](https://github.com/pytorch/pytorch/pull/197328))
- Round the conv bias add to the convolution's fp16/bf16 output dtype under `emulate_precision_casts_on_saved_tensors`, so numerics no longer depend on whether the conv output is saved for backward ([#201713](https://github.com/pytorch/pytorch/pull/201713))
- Fix a crash in pattern-matcher metadata propagation when replacement arguments include `SymInt`s from dynamic shapes ([#201054](https://github.com/pytorch/pytorch/pull/201054))
- Fix a race in the FlyDSL GEMM kernels on ROCm gfx950 that could give wrong results ([#202203](https://github.com/pytorch/pytorch/pull/202203))
- Fix `ZeroDivisionError` when compiling attention whose scale is zero (`softmax(q @ k.T / 0.0) @ v`) ([#203330](https://github.com/pytorch/pytorch/pull/203330))
- Fix infinite recursion in `ModularIndexing`, a 2.15 regression caused by `TruncToInt(Float(0.0))` returning a float ([#204784](https://github.com/pytorch/pytorch/pull/204784))
- Fix scatters rebuilt by the reinplacing pass running on the default stream instead of the user's `torch.cuda.stream`, which could read stale or uninitialized values ([#205925](https://github.com/pytorch/pytorch/pull/205925))
- Fix `torch.roll` with dynamic shapes on MPS ([#206471](https://github.com/pytorch/pytorch/pull/206471))
- Fix `scatter` on a 0-d tensor with an empty index returning a 1-d tensor ([#200310](https://github.com/pytorch/pytorch/pull/200310))
- Keep `@triton.jit` options such as `noinline` on helper functions called by user-defined Triton kernels ([#190885](https://github.com/pytorch/pytorch/pull/190885))
- Fix prologue fusion into a GEMM template when the fused input is also used by another, unfused template input ([#199329](https://github.com/pytorch/pytorch/pull/199329))
- Fix NVGEMM kernels failing with `cudaErrorNoKernelImageForDevice` on GPUs other than SM 10.0 ([#199514](https://github.com/pytorch/pytorch/pull/199514))
- Fix the CPU flex attention template crashing with `ValueError: not enough values to unpack`, or not selecting flex decoding, when q/k are views ([#199540](https://github.com/pytorch/pytorch/pull/199540))
- Fix precompiled header compilation with conda-forge clang++ 21 and later ([#200061](https://github.com/pytorch/pytorch/pull/200061))
- Fix silently wrong results from `triton.multi_kernel` when a subgraph (a `torch.cond` branch or a decompose-K subgraph) reused the parent's multi-kernel names, and from `remove_noop_ops` erasing a `clone` at a nonzero storage offset that feeds `as_strided` or a user-defined Triton kernel (which could also fail with "base must be 16-byte aligned") ([#200214](https://github.com/pytorch/pytorch/pull/200214), [#202409](https://github.com/pytorch/pytorch/pull/202409))
- Fix corrupted gradients in `torch.cond` backward and in autotuned subgraphs that inherited the parent graph's donated-buffer indices ([#192840](https://github.com/pytorch/pytorch/pull/192840))
- Fix races with programmatic dependent launch (`triton.enable_pdl`): kernels now wait before touching buffers that the previous kernel mutated in place and track every kernel that may still be running. Also fix PDL failures under the Triton interpreter ([#199404](https://github.com/pytorch/pytorch/pull/199404), [#199812](https://github.com/pytorch/pytorch/pull/199812), [#202140](https://github.com/pytorch/pytorch/pull/202140))
- Fix `RuntimeError: Input tensor must have contiguous last dimension` from compiled flash attention when Inductor fixed a key or value buffer's layout after the SDPA stride check ([#202297](https://github.com/pytorch/pytorch/pull/202297))
- Fix FlexAttention backward failing to compile on sm_12x GPUs for `head_dim > 128`, and the flash backend failing under `max_autotune` on non-Blackwell GPUs with `score_mod vec_size 4 not supported` ([#198228](https://github.com/pytorch/pytorch/pull/198228), [#202123](https://github.com/pytorch/pytorch/pull/202123))
- Fix dynamic dimensions being specialized by the persistent TMA matmul check (`triton.enable_persistent_tma_matmul`), which made `mark_dynamic` raise `ConstraintViolationError` and recompiled on every new size ([#201920](https://github.com/pytorch/pytorch/pull/201920))
- Fix slice lowering errors under `backed_size_oblivious` for patterns such as `output[1:] = x[:-1]` ([#201763](https://github.com/pytorch/pytorch/pull/201763))
- Fix pattern-matcher replacements failing when dynamic sizes are equal at runtime but not provably equal, a regression in 2.15 that broke some vLLM passes ([#200303](https://github.com/pytorch/pytorch/pull/200303))
- Fix user-defined Triton kernels losing `triton.Config(maxnreg=...)` through autotuning and the autotune cache; a conflicting `maxnreg` launch kwarg is now reported as unsupported instead of silently overriding every config ([#199849](https://github.com/pytorch/pytorch/pull/199849))
- Fix `NameError` in generated code when a user-defined Triton kernel takes a `NamedTuple` as a `tl.constexpr` ([#192531](https://github.com/pytorch/pytorch/pull/192531))
- Fix compile-time autotuning with `triton.autotune_with_sample_inputs=True`: host-side TMA descriptor arguments of user-defined Triton kernels failed with `'Tensor' object has no attribute 'strides'`, and mutated inputs cloned without their strides caused CUDA illegal memory accesses ([#201258](https://github.com/pytorch/pytorch/pull/201258), [#202161](https://github.com/pytorch/pytorch/pull/202161))
- Fix `auto_functionalized_v2 was not removed` and similar errors when a mutable custom op or a Triton kernel takes a `float8_e8m0fnu` input ([#195817](https://github.com/pytorch/pytorch/pull/195817))
- Fix `RecursionError` when generating code for large memory-pool size expressions ([#201484](https://github.com/pytorch/pytorch/pull/201484), [#201510](https://github.com/pytorch/pytorch/pull/201510))
- Fix compiled graphs, gradients and frozen weights staying alive after compilation: a failed pattern match or autotuning config kept its frames alive until the next cyclic garbage collection, and the `candidate_tilings` cache kept the previous compile's graph alive ([#200167](https://github.com/pytorch/pytorch/pull/200167), [#200103](https://github.com/pytorch/pytorch/pull/200103), [#200216](https://github.com/pytorch/pytorch/pull/200216))
- Fix wrong dtype tracking for reused `float16`/`bfloat16` Triton reduction results when `triton.codegen_upcast_to_fp32=False` ([#200073](https://github.com/pytorch/pytorch/pull/200073))
- Fix wrong results from NVGEMM grouped-reduction epilogues whose outputs have singleton dimensions ([#201665](https://github.com/pytorch/pytorch/pull/201665))
- Fix Inductor heuristics that read ROCm `gfx` versions as NVIDIA compute capabilities: RDNA GPUs no longer use the NVIDIA/NVLink communication cost model or B200/GB200 reduction thresholds, and keep their `BLOCK_K=32`/`64` scaled-MM autotuning configs ([#198349](https://github.com/pytorch/pytorch/pull/198349), [#198195](https://github.com/pytorch/pytorch/pull/198195), [#198194](https://github.com/pytorch/pytorch/pull/198194))
- Fix wrong results on ROCm from CK `addmm` kernels on gfx950 and from autotuning the CK forward-convolution template for `conv_transpose` ([#200195](https://github.com/pytorch/pytorch/pull/200195), [#201472](https://github.com/pytorch/pytorch/pull/201472))
- Fix AMD Triton compiler options (`waves_per_eu`, `matrix_instr_nonkdim`, `kpack`) being dropped, and pointer-range hints being dropped for constants in final compilation (so shipped kernels ran slower than benchmarked) or applied to small views of allocations over 2 GiB ([#201352](https://github.com/pytorch/pytorch/pull/201352), [#201282](https://github.com/pytorch/pytorch/pull/201282))
- Apply the partitioned-scatter memory budget on XPU ([#195533](https://github.com/pytorch/pytorch/pull/195533))
- Fix `torch.cat` returning partially uninitialized memory when its inputs are computed in different graph partitions with `graph_partition=True` ([#200865](https://github.com/pytorch/pytorch/pull/200865))
- Fix `TypeError: sub() takes 3 positional arguments but 4 were given` when `aten.add.Scalar` or `aten.sub.Scalar` reaches Inductor with a positional `alpha` ([#200978](https://github.com/pytorch/pytorch/pull/200978))
- Fix a `TypeError` when a traced `prims.var` node passes `correction` positionally ([#203564](https://github.com/pytorch/pytorch/pull/203564))
- Fix an `AssertionError` under `mode="reduce-overhead"` when the forward runs as a CUDA graph but the backward cannot (for example, a backward with no kernels); on a warm AOTAutograd cache hit this also caused a silent cache bypass ([#202857](https://github.com/pytorch/pytorch/pull/202857))
- Fix `backend="cudagraphs"` skipping CUDA graphs on mutation of a recorded input when `triton.cudagraph_trees=False` ([#202858](https://github.com/pytorch/pytorch/pull/202858))
- Fix `torch._dynamo.override_cudagraphs(fwd=True)` being undone when `torch.compile` options set `triton.cudagraphs=False` ([#202419](https://github.com/pytorch/pytorch/pull/202419))
- Fix wrong results when a mutating user-defined Triton kernel or custom op writes one alias of a tensor while reading another after Inductor removed a copy; a tensor passed to such an op through several arguments (for example `kernel(z, z)`) is now materialized once instead of once per argument ([#203282](https://github.com/pytorch/pytorch/pull/203282))
- Fix compiled graphs returning one tensor for two distinct outputs, as in `return base.clone(), base.clone()` ([#203433](https://github.com/pytorch/pytorch/pull/203433))
- Fix user-defined Triton kernels dropping the `ctas_per_cga` cluster shape of their `triton.Config` under `torch.compile` and across autotune cache round trips; as in eager, a launch whose grid is not a multiple of the cluster shape now fails ([#203285](https://github.com/pytorch/pytorch/pull/203285))
- Fix `ZeroDivisionError: division by zero` in epilogue fusion with `max_autotune=True` on AMD CDNA GPUs such as MI300X ([#204152](https://github.com/pytorch/pytorch/pull/204152))
- Fix inflated autotuning timings for short kernels on XPU by enlarging the cache flush buffer used in benchmarking ([#202521](https://github.com/pytorch/pytorch/pull/202521))
- Fix Origami GEMM config selection on ROCm ignoring user config overrides and failing compilation on selector errors; it now falls back to the regular config generator ([#203865](https://github.com/pytorch/pytorch/pull/203865))
- Fix the `batch_linear_lhs` fusion silently miscompiling when a fused linear output reaches `as_strided` through a view, and changing aliasing when a non-ATen op receives two aliases of one output ([#202137](https://github.com/pytorch/pytorch/pull/202137), [#201534](https://github.com/pytorch/pytorch/pull/201534))
- Fix CUDA BF16/FP16 addition and subtraction with a Python scalar under `emulate_precision_casts=True` rounding the scalar to low precision and diverging from eager ([#203999](https://github.com/pytorch/pytorch/pull/203999))
- Fix wrong values from the functional `aten.resize` lowering (what `resize_` and `resize_as_` become after functionalization) for padded, permuted, or sliced inputs ([#204633](https://github.com/pytorch/pytorch/pull/204633))
- Fix kernels that need oversized shared memory (sm_107): the static CUDA launcher silently recompiled them with `num_stages=1`, and AOTInductor failed with `invalid argument` ([#199309](https://github.com/pytorch/pytorch/pull/199309))
- Fix `CUDA_ERROR_INVALID_VALUE` when an expression on a zero-dimensional CPU tensor is fused into a GPU kernel ([#203407](https://github.com/pytorch/pytorch/pull/203407))
- Fix intermittent `g++: fatal error: cannot execute 'cc1plus'` during parallel C++ compilation, caused by compile threads reading the process environment while it changed ([#204629](https://github.com/pytorch/pytorch/pull/204629))
- Fix float64 constants being truncated in generated Triton code when an index expression is computed on the device (for example with `prefer_nd_tiling=True`) ([#203235](https://github.com/pytorch/pytorch/pull/203235))
- Fix a Triton compile error when `libdevice.floor`, `ceil`, or `trunc` received integer index expressions under dynamic shapes ([#203406](https://github.com/pytorch/pytorch/pull/203406))
- Fix nondeterministic NaNs from mm/bmm Triton templates with a fused prologue when `BLOCK_K` does not divide K ([#205373](https://github.com/pytorch/pytorch/pull/205373))
- Fix the reinplacing pass silently changing a returned value when a later op overwrites the storage that an in-placed result was made to alias ([#205354](https://github.com/pytorch/pytorch/pull/205354))
- Fix a `KeyError` in max-autotune when a `MultiTemplateBuffer` with a layout conflict falls back to an extern choice that has no recorded timing (for example `addmm` with `force_shape_pad=True`) ([#205680](https://github.com/pytorch/pytorch/pull/205680))
- Fix memory access faults or wrong results with `inplace_buffers` when a kernel wrote its output into a buffer it also read indirect indices from, as in `torch.gather(x, 1, torch.topk(s, k).indices)` ([#205499](https://github.com/pytorch/pytorch/pull/205499))
- Fix accuracy loss in `decompose_k` for long-K bf16 matmuls by skipping splits whose chunk exceeds the new `torch._inductor.config.triton.decompose_k_max_k_per_split` (default 16384, `TORCHINDUCTOR_DECOMPOSE_K_MAX_K_PER_SPLIT`, 0 disables) ([#204894](https://github.com/pytorch/pytorch/pull/204894))
- Fix Inductor selecting the CUTLASS C++ GEMM backend on CUDA architectures it does not support (such as sm_107, sm_110, and sm_120), where it failed or generated unusable kernels ([#205809](https://github.com/pytorch/pytorch/pull/205809))
- Fix wrong values on CPU when a pointwise op was fused with a scatter whose values are not injective ([#203784](https://github.com/pytorch/pytorch/pull/203784))
- Fix memory corruption when a buffer reused a `torch.cat` input view in place, and NaN outputs from split-scan kernels under `coordinate_descent_tuning` ([#206294](https://github.com/pytorch/pytorch/pull/206294))
- Fix the opt-in B2B GEMM pass (`b2b_gemm_pass`): FP32 inputs used TF32 precision and outputs were always converted to FP16, and dynamic shapes failed to compile ([#204697](https://github.com/pytorch/pytorch/pull/204697), [#189675](https://github.com/pytorch/pytorch/pull/189675))
- Fix `InductorError: ValueError: The argument '-((0))' is not comparable.` when compiling some indexing patterns with dynamic shapes ([#205884](https://github.com/pytorch/pytorch/pull/205884))
- Fix a `KeyError` when compiling `scan` or `map` whose length is derived from a dynamic size ([#206148](https://github.com/pytorch/pytorch/pull/206148))
- Fix `AssertionError: compiled_graph.cudagraph_info must not be None` when a graph compiled without CUDA graphs is loaded with CUDA graphs on, as with a precompile artifact or an AOTAutograd cache hit after `torch._dynamo.override_cudagraphs` ([#206159](https://github.com/pytorch/pytorch/pull/206159))
- Fix Python scalar constants in low-precision ops being rounded through a temporary accelerator tensor during tracing, which could introduce a new symbol; they are now rounded on the host ([#207031](https://github.com/pytorch/pytorch/pull/207031))
- Fix `CppCompileError` on CPU for FP16/BF16 reductions stored to two outputs ([#206139](https://github.com/pytorch/pytorch/pull/206139))
- Restore input size and stride asserts in graph partitions, which were dropped with graph partitioning plus CUDA graphs or a custom partition wrapper, so inputs with an unexpected layout raise `AssertionError` instead of silently producing wrong results ([#203579](https://github.com/pytorch/pytorch/pull/203579))
- Fix FakeTensor shape inference for the `log_sigmoid_forward` buffer on MPS and out-of-tree (PrivateUse1) backends, which made `torch.compile` and export fail with `MetadataMismatchError ... Shapes torch.Size([0]) and torch.Size([4]) are not equal!` ([#197530](https://github.com/pytorch/pytorch/pull/197530))
- Fix overlap-preserving collective bucketing accepting invalid bucket plans that could create cycles in the graph, caused by an incomplete rollback of rejected candidates ([#199485](https://github.com/pytorch/pytorch/pull/199485))
- Keep Inductor deterministic mode on after the first compiled frame; `torch.set_deterministic_debug_mode("warn"/"error")` now also turns on Inductor's deterministic mode and `"default"` turns it off ([#204320](https://github.com/pytorch/pytorch/pull/204320))
  <!-- REVIEW: release notes: inductor; the `set_deterministic_debug_mode` behavior change may warrant a bc breaking review -->
- Fix wrong results on ROCm when an Inductor kernel reads or writes a graph input that `as_strided` rebases to a negative storage offset ([#196115](https://github.com/pytorch/pytorch/pull/196115))
- Fix Inductor on ROCm generating AMD buffer loads and stores for graph inputs that `as_strided` rebases to a negative storage offset; kernels that access such inputs no longer use buffer ops ([#196115](https://github.com/pytorch/pytorch/pull/196115))
  <!-- REVIEW: An earlier land of this PR is in the skip-1 slice; keep only one entry. -->
- Fix `TypeError: _patched_convert_single_arg() got an unexpected keyword argument 'is_constexpr'` in CuTe DSL code with CUTLASS 4.7, raised after PyTorch's vendored QuACK is imported ([#199321](https://github.com/pytorch/pytorch/pull/199321))
- Fix Inductor's QuACK symmetric GEMM path for `X @ X.T` on SM100 failing with `NameError: cannot access free variable 'split_idx'` when another copy of QuACK was imported first; PyTorch's vendored QuACK also no longer patches CuTe DSL preprocessing for every kernel in the process, such as FlashAttention 4 ([#200710](https://github.com/pytorch/pytorch/pull/200710))
- Fix `Cubin file saved by TritonBundler not found` errors when Inductor rebuilds a static Triton launcher for a kernel it already loaded ([#200459](https://github.com/pytorch/pytorch/pull/200459))
- Fix max-autotune with `autotune_cudagraph_benchmarking` timing multi-kernel and lazily autotuned candidates outside the CUDA graph, which could pick the wrong candidate ([#200460](https://github.com/pytorch/pytorch/pull/200460))
- Fix a Triton compilation error for grouped reductions over float16 or bfloat16 followed by a bitcast (for example `amin` over fp16 groups, then `.view(torch.int16)`) ([#200463](https://github.com/pytorch/pytorch/pull/200463))
- Fix `torch.compile` raising `TypeError` in Inductor's `assert_alignment` when `nn.MultiheadAttention`'s fast path (`_native_multi_head_attention`) runs with `need_weights=False` ([#202041](https://github.com/pytorch/pytorch/pull/202041))
- Skip Blackwell TMA matmul autotuning configs that need transposed FP32 tcgen05 operands, which Triton cannot compile ([#196769](https://github.com/pytorch/pytorch/pull/196769))
- Fix the native matmul lowering (`torch._inductor.config.triton.native_matmul`): honor `out_dtype` in `mm`/`bmm`, keep the output shape of `addmm` with `alpha=0`, lower `baddbmm` with `alpha=0, beta=0`, and fix fusing an `mm` with a `bmm`; also add an `InductorChoices.use_native_matmul` hook for out-of-tree backends ([#204025](https://github.com/pytorch/pytorch/pull/204025))
- Fix `ModularIndexing` simplification producing wrong index expressions for non-integer multiples of the period, and raising `PolynomialError` for bases containing a `Piecewise` ([#200418](https://github.com/pytorch/pytorch/pull/200418))
- Fix user-defined Triton kernels launched without a parameter that has a default: `torch.compile` now binds the default for mutation analysis, so in-place launches no longer write back an unmodified clone over the kernel's output ([#204483](https://github.com/pytorch/pytorch/pull/204483))
### performance
- Partition persistent and looped reductions separately in combo kernels unless `benchmark_combo_kernel` or `combo_kernel_per_subkernel_blocks` is set, so neither runs with the other's config ([#200699](https://github.com/pytorch/pytorch/pull/200699))
- Treat Jetson Thor (SM 11.0) as datacenter Blackwell, enabling the Blackwell persistent TMA and CuTeDSL grouped mm templates ([#202001](https://github.com/pytorch/pytorch/pull/202001))
- Remap flex attention Triton programs across XCCs on ROCm gfx942/gfx950 for better L2 reuse (1.1-1.2x geomean on MI350X, up to 1.4x with causal masks), controlled by the new `NUM_XCCS` kernel option ([#204453](https://github.com/pytorch/pytorch/pull/204453))
- Clamp out-of-range flex attention captured-buffer indices instead of wrapping them with a modulo, speeding up sequence lengths that are not block multiples (up to 1.7x forward) ([#204156](https://github.com/pytorch/pytorch/pull/204156))
- Extend the partitioned scatter optimization (on by default on ROCm) to `index_add`, `scatter_add`, `scatter_reduce` and masked accumulating `index_put` ([#194078](https://github.com/pytorch/pytorch/pull/194078))
- Prune ROCm GEMM autotuning configs whose `BLOCK_K` underfills the packed MFMA operand, and generate `kpack=2` only where it changes code, reducing autotuning time ([#191628](https://github.com/pytorch/pytorch/pull/191628))
- Remove redundant `cat`/`split_with_sizes` pairs that use equivalent negative and positive dims ([#196943](https://github.com/pytorch/pytorch/pull/196943))
- Fix a regression where a `torch.cat` input consumed by another input of the same `cat` disabled the pointwise `cat` lowering ([#194859](https://github.com/pytorch/pytorch/pull/194859))
- Fuse native matmul row reductions as a rank-2 persistent reduction ([#193292](https://github.com/pytorch/pytorch/pull/193292))
- Stop reads that are broadcast along the reduction from making a reduction OUTER and splitting it ([#200739](https://github.com/pytorch/pytorch/pull/200739))
- Tune separate Blackwell automatic warp-specialization GEMM config sets for `mm` and `addmm` ([#199864](https://github.com/pytorch/pytorch/pull/199864))
- Eliminate redundant downcast/upcast round trips under `emulate_precision_casts=True` ([#198296](https://github.com/pytorch/pytorch/pull/198296))
- Add small swapped 128x32 tiles to the SM100 flex_gemm search for skinny dense `mm` (M <= 128) ([#199040](https://github.com/pytorch/pytorch/pull/199040))
- Reduce scheduler compile time for wide fused nodes by avoiding eager metadata walks during fusion checks ([#195515](https://github.com/pytorch/pytorch/pull/195515))
- Reduce compile time on large graphs: fix a kernel-metadata cache that almost always missed (98s to 2.5s on one training backward graph), and remove quadratic work in index simplification, C++ kernel argument counting and foreach-node fusion ([#200953](https://github.com/pytorch/pytorch/pull/200953), [#200984](https://github.com/pytorch/pytorch/pull/200984), [#201084](https://github.com/pytorch/pytorch/pull/201084), [#201092](https://github.com/pytorch/pytorch/pull/201092))
- Fuse producers of template inputs used only in the epilogue, such as a computed `addmm`/`baddbmm` bias, into the template's output store ([#200591](https://github.com/pytorch/pytorch/pull/200591))
- Benchmark every pending template fusion that shares a compiled kernel, so repeated layers no longer stay unfused ([#200211](https://github.com/pytorch/pytorch/pull/200211))
- Reuse an existing dtype conversion across metadata-only views instead of converting the view again ([#196777](https://github.com/pytorch/pytorch/pull/196777))
- Realize moderately expensive producers of wide broadcasts instead of recomputing them for every element (`realize_broadcast_reuse_threshold`) ([#202772](https://github.com/pytorch/pytorch/pull/202772))
- Give very large short reductions their own kernel instead of sharing a combo kernel, removing combo-kernel regressions of up to 18.7% ([#200700](https://github.com/pytorch/pytorch/pull/200700))
- Speed up online softmax combines in Triton kernels by about 1.11x ([#201073](https://github.com/pytorch/pytorch/pull/201073))
- Lower division by a constant to a reciprocal multiply in CuTeDSL-generated code, always for powers of two and for other constants under `fast_math` ([#201085](https://github.com/pytorch/pytorch/pull/201085))
- Reduce host launch overhead for statically launched XPU Triton kernels with a vectorcall fast launcher, as on CUDA (for example, a host-bound densenet121 inference step drops from about 7.5 ms to 6.5 ms) ([#200916](https://github.com/pytorch/pytorch/pull/200916))
- Add opt-in C++ backend flags that speed up generated CPU code: `cpp.sqrt_without_errno` (scalar `sqrt`/`rsqrt` without errno side effects), `cpp.simd_horizontal_reduction` (AVX2 shuffle-tree horizontal reductions in clang builds), `cpp.force_inline_welford` (always inline the Welford helpers; also `TORCHINDUCTOR_CPP_FORCE_INLINE_WELFORD=1`), and `cpp.vec_exp_u20` (vectorized float `exp` with the faster `exp_u20`) ([#203519](https://github.com/pytorch/pytorch/pull/203519), [#203835](https://github.com/pytorch/pytorch/pull/203835), [#204139](https://github.com/pytorch/pytorch/pull/204139), [#204290](https://github.com/pytorch/pytorch/pull/204290))
- Add opt-in `torch._inductor.config.cpp.enable_cpu_flash_attention_decomposition`, which replaces FP32 CPU flash attention (`aten._scaled_dot_product_flash_attention_for_cpu`) with Inductor-generated kernels when only the attention output is used ([#203978](https://github.com/pytorch/pytorch/pull/203978))
- Keep using the cached fast Triton kernel launcher while the profiler is active, so profiled runs no longer show host overhead that unprofiled runs do not have ([#203702](https://github.com/pytorch/pytorch/pull/203702))
- Build more host-side TMA descriptors for Triton GEMM templates: from sizes read at launch, so templates keep host-side TMA under dynamic shapes, and for fused epilogue loads and the template store ([#202612](https://github.com/pytorch/pytorch/pull/202612), [#194414](https://github.com/pytorch/pytorch/pull/194414))
- Speed up FakeTensor metadata refresh after localized rewrites in the reinplacing pass, including through lowerings and subgraphs, reducing compile time on large graphs ([#204337](https://github.com/pytorch/pytorch/pull/204337), [#205352](https://github.com/pytorch/pytorch/pull/205352))
- Use Origami to select Triton FlexAttention forward configs on ROCm gfx950 when `rocm-origami` is installed, cutting autotuning candidates and compile time ([#196714](https://github.com/pytorch/pytorch/pull/196714))
- Add opt-in `torch._inductor.config.triton.sm100_outer_reduction_r0_block_8` (`TORCHINDUCTOR_SM100_OUTER_REDUCTION_R0_BLOCK_8=1`), a faster config for outer reductions with one dynamic dimension on compute capability 10.0 GPUs such as B200 ([#204114](https://github.com/pytorch/pytorch/pull/204114))
- Remove no-op `slice` and `slice_scatter` ops whose negative start index covers the whole dimension under dynamic shapes ([#201746](https://github.com/pytorch/pytorch/pull/201746))
- Speed up `max_pool2d_with_indices_backward` with a fast path for non-overlapping windows in its decomposition; eligible XPU configurations now compile instead of falling back ([#195124](https://github.com/pytorch/pytorch/pull/195124))
- Add `torch._inductor.config.reinplace_scatter_chain_threshold` (`TORCHINDUCTOR_REINPLACE_SCATTER_CHAIN_THRESHOLD`, off by default): scatter chains longer than the threshold are mutated in place instead of fused into one kernel that loads every input in each thread block ([#204118](https://github.com/pytorch/pytorch/pull/204118))
- Hoist size-only `FloorDiv` expressions out of kernel indexing under dynamic shapes, as was already done for `ceiling` (for example, about 1.2x faster FP8 block-cast kernels on GB200 with `dynamic=True`) ([#205053](https://github.com/pytorch/pytorch/pull/205053))
- Include the final reduction of per-split partials when autotuning mix-order reduction split sizes, so it picks split sizes that are faster end to end ([#199195](https://github.com/pytorch/pytorch/pull/199195))
- Remove a full-buffer copy when a custom op that mutates its arguments writes into slices of a buffer that is then copied back onto itself, by dropping no-op self `slice_scatter`s and reinplacing scatters into `auto_functionalized_v2` bases ([#203888](https://github.com/pytorch/pytorch/pull/203888))
- Speed up looped online-softmax reductions, such as cross-entropy over a large vocabulary, by selecting masked values instead of multiplying by the mask (up to 17% faster on some kernels) ([#204321](https://github.com/pytorch/pytorch/pull/204321))
- Add opt-in `torch._inductor.config.triton.split_reductions_as_grid`, which keeps a split reduction's axis at its real extent and puts the split on the grid, so the first-stage load can use a block pointer or tensor descriptor ([#184946](https://github.com/pytorch/pytorch/pull/184946))
- Reuse Triton template modules precompiled in compile workers instead of compiling them again in the parent process, reducing max-autotune compile time ([#203166](https://github.com/pytorch/pytorch/pull/203166))
- Let buffers whose sizes depend on unbacked symbols share memory-planning pools with other buffers when `memory_planning` is enabled ([#206323](https://github.com/pytorch/pytorch/pull/206323))
- Match the masked scaled-dot-product attention pattern that scales scores with `mul(scale)`, as many Hugging Face Transformers models do, so it fuses into SDPA like the `div(inv_scale)` form (2-3.5x faster in CPU benchmarks) ([#202595](https://github.com/pytorch/pytorch/pull/202595))
- Add persistent and non-persistent Triton mm templates for BF16/FP16 on Intel Xe2+ GPUs (1.2x geomean Triton GEMM speedup across 101 LLM shapes on Arc Pro B60) ([#200893](https://github.com/pytorch/pytorch/pull/200893))
- Reduce host overhead per launch of FlexGEMM kernels that use the QuACK backend by caching the cache-directory lookup: 137 to 73 us per call in one benchmark ([#199846](https://github.com/pytorch/pytorch/pull/199846))
- Fuse consumers that forward a producer's live values when the producer writes non-overlapping padded rows (row pitch wider than its width), instead of requiring dense writes ([#200462](https://github.com/pytorch/pytorch/pull/200462))
- Speed up fixed-lane reads of 16-bit live tiles in nested reductions by bitcasting the whole tile once and splitting packed 32-bit pairs, which especially helps on MI350X ([#200464](https://github.com/pytorch/pytorch/pull/200464))
- Fuse consumers that read a fixed lane of each group into outer-plus-grouped nested reductions, so patterns such as layer norm followed by a per-group pack compile to one kernel instead of materializing the normalized tensor ([#200465](https://github.com/pytorch/pytorch/pull/200465))
- Fuse reduced-width epilogues that read a fixed element of each reduction group (for example `v.amax(-1) + v[:, 7]`) into persistent reductions, reading the value from registers instead of reloading it ([#200466](https://github.com/pytorch/pytorch/pull/200466))
- Skip max-autotune matmul configurations on Blackwell that need transposed FP32/TF32 MMA operands, which Triton cannot compile, reducing compile time ([#196769](https://github.com/pytorch/pytorch/pull/196769))
### docs
- Clarify when to use `torch.library.wrap_triton` with `triton_op`, with an example ([#204238](https://github.com/pytorch/pytorch/pull/204238))
### devs
- Let out-of-tree backends opt into the static Triton launcher with `register_statically_launched_kernel`, be found automatically for GPU autotuning benchmarks through their registered `DeviceInterface`, and override the generated Triton driver setup through `TritonKernel.gen_driver_setup` ([#196952](https://github.com/pytorch/pytorch/pull/196952), [#199806](https://github.com/pytorch/pytorch/pull/199806), [#200982](https://github.com/pytorch/pytorch/pull/200982))
- Document the invariants and idioms of post-grad FX passes in `torch/_inductor/fx_passes/README.md` ([#200690](https://github.com/pytorch/pytorch/pull/200690))
- Add an `InductorChoices.multi_template_fusion_decision` hook that lets a custom choices handler decide whether a `MultiTemplateBuffer` fuses and which template it is finalized to ([#202668](https://github.com/pytorch/pytorch/pull/202668))
- Fix `TemplateBuffer.build_multi_outputs` for external template backends such as Helion: an output that the graph returned and reused failed with `AttributeError: 'MultiOutput' object has no attribute 'data'`, and returned outputs were copied by an extra kernel ([#205348](https://github.com/pytorch/pytorch/pull/205348))
### not user facing
- Delete the dead Python AOTI package `compile_so` path ([#195953](https://github.com/pytorch/pytorch/pull/195953))
- Stabilize the `index_put` masked-fill test on RX 7900 ([#200045](https://github.com/pytorch/pytorch/pull/200045))
- Suppress `CachingAutotuner` plugins during compile-time fusion benchmarking ([#199755](https://github.com/pytorch/pytorch/pull/199755))
- Preserve rank-0 tensor pointer loads for MTIA wrappers ([#200072](https://github.com/pytorch/pytorch/pull/200072))
- Add a Blackwell persistent TMA `bmm` template with warp-specialization, 2-CTA and rank-3 TMA store support, not yet in the default `bmm` autotuning choices ([#195773](https://github.com/pytorch/pytorch/pull/195773), [#195774](https://github.com/pytorch/pytorch/pull/195774), [#195775](https://github.com/pytorch/pytorch/pull/195775), [#196850](https://github.com/pytorch/pytorch/pull/196850), [#196363](https://github.com/pytorch/pytorch/pull/196363), [#200122](https://github.com/pytorch/pytorch/pull/200122))
- Support variable-length-K grouped GEMMs, full-tile captures in varlen-M grouped GEMMs, paired fragment reductions, stored accumulators, interleaved two-lane epilogue tensors and chunked GLU outputs in the private FlexGEMM backend ([#199808](https://github.com/pytorch/pytorch/pull/199808), [#200696](https://github.com/pytorch/pytorch/pull/200696), [#192894](https://github.com/pytorch/pytorch/pull/192894), [#193197](https://github.com/pytorch/pytorch/pull/193197), [#201087](https://github.com/pytorch/pytorch/pull/201087), [#201199](https://github.com/pytorch/pytorch/pull/201199))
- Fix sm120 configs, non-TMA-loadable tile captures and per-call CPU overhead in the private FlexGEMM backend, and rename its `tuned` kernel option to `autotune` ([#196667](https://github.com/pytorch/pytorch/pull/196667), [#201086](https://github.com/pytorch/pytorch/pull/201086), [#200712](https://github.com/pytorch/pytorch/pull/200712), [#201088](https://github.com/pytorch/pytorch/pull/201088))
- Add a dispatch budget, `incremental_autotune_max_dispatches`, for the internal incremental autotuning plugin ([#196501](https://github.com/pytorch/pytorch/pull/196501))
- Support Triton compile_iq collection for an internal Triton build ([#200961](https://github.com/pytorch/pytorch/pull/200961))
- Add an MTIA C++ wrapper scaffold and fix MTIA 0-d tensor argument handling ([#200206](https://github.com/pytorch/pytorch/pull/200206), [#200405](https://github.com/pytorch/pytorch/pull/200405))
- Split the user-defined Triton kernel transitive-closure helper so extensions can filter imported modules ([#198050](https://github.com/pytorch/pytorch/pull/198050))
- Replace the mixed-order reduction fusion threshold checks with `guard_or_false`, with no behavior change ([#201159](https://github.com/pytorch/pytorch/pull/201159))
- Clean up a static TMEM retry helper in the static Triton launcher ([#201902](https://github.com/pytorch/pytorch/pull/201902))
- Log the TF32 advisory only on GPUs that support TF32, and enable related ROCm tests ([#199951](https://github.com/pytorch/pytorch/pull/199951))
- Make the select-algorithm tests device-agnostic and enable them on XPU ([#197717](https://github.com/pytorch/pytorch/pull/197717))
- Clean up references to the removed mix-order ratio gate ([#196581](https://github.com/pytorch/pytorch/pull/196581))
- Replace `Any` with `object` in Inductor cache keys and auto-chunker metadata ([#200332](https://github.com/pytorch/pytorch/pull/200332), [#200333](https://github.com/pytorch/pytorch/pull/200333))
- Register the test-only `_inductor_test::realize` op once to `CompositeExplicitAutograd` ([#201855](https://github.com/pytorch/pytorch/pull/201855))
- Fix test hangs from a `fresh_cache()` leaked by a skip in `setUp`, and make the frozen-kernel cache locks reentrant ([#202834](https://github.com/pytorch/pytorch/pull/202834))
- Test fixes and skips: ROCm OpInfo xfails, numerical xfails, signed-zero relu, FA4 scalar captures, vendored QuACK dependencies, SM90+ TMA gating, AOTI ABI-compat loading, `tl.constexpr` annotations, CUTLASS cache keys, combo-kernel fusion pinning, `batch_linear_lhs` coverage, cooperative reductions on small GPUs, ROCm arch gates, AOTI TMA descriptors, atomic contention, FP8 SM thresholds, CPU `max_min_bool`, duplicate codegen test collection and CPU bfloat16 `dtypeview` ([#199971](https://github.com/pytorch/pytorch/pull/199971), [#200534](https://github.com/pytorch/pytorch/pull/200534), [#200549](https://github.com/pytorch/pytorch/pull/200549), [#200562](https://github.com/pytorch/pytorch/pull/200562), [#200658](https://github.com/pytorch/pytorch/pull/200658), [#200988](https://github.com/pytorch/pytorch/pull/200988), [#200963](https://github.com/pytorch/pytorch/pull/200963), [#199033](https://github.com/pytorch/pytorch/pull/199033), [#200561](https://github.com/pytorch/pytorch/pull/200561), [#200861](https://github.com/pytorch/pytorch/pull/200861), [#196217](https://github.com/pytorch/pytorch/pull/196217), [#201531](https://github.com/pytorch/pytorch/pull/201531), [#202242](https://github.com/pytorch/pytorch/pull/202242), [#202313](https://github.com/pytorch/pytorch/pull/202313), [#202309](https://github.com/pytorch/pytorch/pull/202309), [#202759](https://github.com/pytorch/pytorch/pull/202759), [#202392](https://github.com/pytorch/pytorch/pull/202392), [#203125](https://github.com/pytorch/pytorch/pull/203125), [#203173](https://github.com/pytorch/pytorch/pull/203173), [#202987](https://github.com/pytorch/pytorch/pull/202987))
- [BE-week] [inductor] Skip bf16-operand qlinear binary cases without oneDNN bf16 support ([#203083](https://github.com/pytorch/pytorch/pull/203083))
- [BE-week] [inductor] Run test_unbacked_float_item without requiring a GPU ([#203172](https://github.com/pytorch/pytorch/pull/203172))
- [inductor][test] Loosen numeric tolerance in test_multi_workspace_allocation ([#203026](https://github.com/pytorch/pytorch/pull/203026))
- [BE-week] [inductor] Move the pin_memory constructor tests to an accelerator-only class ([#203156](https://github.com/pytorch/pytorch/pull/203156))
- [BE-week] [inductor] Let RUN_CPU tests run in the nogpu_NO_AVX2 CI job ([#203079](https://github.com/pytorch/pytorch/pull/203079))
- [BE-week] [inductor] Stop running inductor CPU test classes on GPU jobs ([#203257](https://github.com/pytorch/pytorch/pull/203257))
- [inductor][test] Fix flaky test_checkpointing_resets_persistent_refs id() comparison ([#203633](https://github.com/pytorch/pytorch/pull/203633))
- [inductor][test] Pin is_fbcode() to False in test_rocm_link_libtorch_links_amdhip64 (#203701) ([#203701](https://github.com/pytorch/pytorch/pull/203701))
- [inductor] test_flex_decoding: skip the pinned BLOCK_M=256 GQA cases on MIG slices ([#203024](https://github.com/pytorch/pytorch/pull/203024))
- [inductor] Reduce SM100 CUTLASS EVT test combinations ([#203649](https://github.com/pytorch/pytorch/pull/203649))
- [inductor][test] Keep test_3layer_split_reduction a 3-layer split on small-SM GPUs ([#204122](https://github.com/pytorch/pytorch/pull/204122))
- [inductor][regional-aoti] Add region config and marking API (#201014) ([#201014](https://github.com/pytorch/pytorch/pull/201014))
- [inductor] Centralize Inductor lazy-init device resolution ([#204157](https://github.com/pytorch/pytorch/pull/204157))
- [inductor][ci] Apply TorchScript model exclusions to AOTI benchmarks ([#204265](https://github.com/pytorch/pytorch/pull/204265))
- [3c/6][inductor][XPU] Add batch_linear_lhs copy and dropout regressions ([#202138](https://github.com/pytorch/pytorch/pull/202138))
- [inductor][regional-aoti] Capture region calls at module boundaries (#201090) ([#201090](https://github.com/pytorch/pytorch/pull/201090))
- [3d/6][inductor][XPU] Cover batch_linear_lhs multi-output raw-storage guards ([#202139](https://github.com/pytorch/pytorch/pull/202139))
- [inductor][test] Avoid racing eager D2H copy in event sync test ([#204626](https://github.com/pytorch/pytorch/pull/204626))
- [inductor][test] Keep the Inductor cache dir off sys.path in subprocess tests ([#205060](https://github.com/pytorch/pytorch/pull/205060))
- [XPU][Inductor] Move XPU architecture helpers out of testing ([#203320](https://github.com/pytorch/pytorch/pull/203320))
- [inductor][test] Keep test_small_strided_read_keeps_outer_reduction below the num_splits vote threshold on MIG slices ([#205339](https://github.com/pytorch/pytorch/pull/205339))
- [inductor][test] Skip SM-count-dependent split-reduction tests on small GPUs ([#205342](https://github.com/pytorch/pytorch/pull/205342))
- [precompile] Freeze every candidate of a kernel mid incremental autotuning so serving finishes the tuning ([#205372](https://github.com/pytorch/pytorch/pull/205372))
- [4/6][inductor][XPU] Add batch_linear_lhs alias and conversion regressions ([#201533](https://github.com/pytorch/pytorch/pull/201533))
- [Inductor] correct fake tensor storage equality ([#205351](https://github.com/pytorch/pytorch/pull/205351))
- [inductor][ROCm] Relax tolerance in test_reduction_comprehensive_padding_stride to fix MI200 failure ([#190534](https://github.com/pytorch/pytorch/pull/190534))
- [Inductor][test] Expect host-side TMA loads under dynamic shapes in Blackwell addmm and scaled_mm tests ([#205343](https://github.com/pytorch/pytorch/pull/205343))
- [inductor][test] Cover nested-cat view bounds and chunk values (#205202) ([#205202](https://github.com/pytorch/pytorch/pull/205202))
- [inductor] Skip test_unregistered_graph_tree_backend_fallback without XPU ([#205570](https://github.com/pytorch/pytorch/pull/205570))
- [inductor] Fix compile_on_one_rank Triton compiles in forked compile workers ([#205618](https://github.com/pytorch/pytorch/pull/205618))
  <!-- REVIEW: Kept here because the crash it fixes came from #198952, which is new in 2.16; move to bug fixes if that change shipped earlier. -->
- [Inductor] derive view copybacks from the current graph ([#205929](https://github.com/pytorch/pytorch/pull/205929))
- [inductor][test] Exclude sidecar cold start from compile worker watchdog waits (#206261) ([#206261](https://github.com/pytorch/pytorch/pull/206261))
- [xpu][inductor] update Intel Triton commit pin ([#202222](https://github.com/pytorch/pytorch/pull/202222))
- [inductor] Split GuardedCache.iterate_over_candidates into local and remote helpers ([#205871](https://github.com/pytorch/pytorch/pull/205871))
- [inductor] Collapse the duplicated hit bookkeeping in GuardedCache.find_guarded_entry ([#205872](https://github.com/pytorch/pytorch/pull/205872))
- [inductor] Share the extern-libs key lookup between FxGraphCache's save and load paths ([#205873](https://github.com/pytorch/pytorch/pull/205873))
- [inductor] Move AutotuneCache.save's entry serialization next to the code that reads it ([#205875](https://github.com/pytorch/pytorch/pull/205875))
- [inductor] Disable pointwise autotune in avoid_modular_indexing tests ([#205924](https://github.com/pytorch/pytorch/pull/205924))
- Roll out incremental autotuning for reduction kernels (#206365) ([#206365](https://github.com/pytorch/pytorch/pull/206365))
- [inductor] Split MultiKernelBase out of MultiKernel ([#206670](https://github.com/pytorch/pytorch/pull/206670))
- [inductor] Split codegen_node_schedule into build and define steps ([#206671](https://github.com/pytorch/pytorch/pull/206671))
- [inductor] Remove the cudagraph annotation block from FxGraphHashDetails ([#206994](https://github.com/pytorch/pytorch/pull/206994))
- [inductor] Trim check_for_mutation's comment to the invariant ([#204531](https://github.com/pytorch/pytorch/pull/204531))
- Let `flex_gemm` output transforms compose with captured tensors, auxiliary outputs and varlen-M reductions, and fix varlen-M grouped reductions writing every expert's rows at offset 0 ([#201127](https://github.com/pytorch/pytorch/pull/201127))
### security
- Parse compiler bisector state files with `ast.literal_eval` instead of `eval`, so a state file can no longer execute code ([#205235](https://github.com/pytorch/pytorch/pull/205235))
  <!-- REVIEW: Hardening with no reported exploit; confirm it belongs under security rather than improvements. -->
