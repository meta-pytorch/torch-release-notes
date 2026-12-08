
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## inductor
### bc breaking
- `torch.logcumsumexp` rejects integer and bool inputs on every device and under `torch.compile` ([#197808](https://github.com/pytorch/pytorch/pull/197808))

  Compiled code used to trace integer inputs, returning a 0-d input unchanged on CPU and crashing in Triton on CUDA. In eager, 0-d and empty integer inputs on CUDA and XPU returned meaningless results. Eager now raises `NotImplementedError` on every device, and compiled code fails while tracing with `logcumsumexp(): input dtype should be either floating point or complex. Got torch.int64 instead.` Cast the input to a floating-point dtype first.

  Version 2.15:
  ```python
  >>> x = torch.tensor(3)
  >>> torch.compile(lambda t: torch.logcumsumexp(t, 0), fullgraph=True)(x)
  tensor(3)
  ```

  Version 2.16:
  ```python
  >>> torch.compile(lambda t: torch.logcumsumexp(t, 0), fullgraph=True)(x)
  torch._dynamo.exc.TorchRuntimeError: ... logcumsumexp(): input dtype should be either floating point or complex. Got torch.int64 instead.
  >>> torch.compile(lambda t: torch.logcumsumexp(t, 0), fullgraph=True)(x.float())
  tensor(3.)
  ```
  <!-- REVIEW: CUDA/XPU eager change not run (CPU only). ATen change; owner may prefer python_frontend. -->
- Triton autotuning configs include `Config.extra_options` in their identity, and non-JSON-serializable `extra_options` raise `TypeError` ([#201695](https://github.com/pytorch/pytorch/pull/201695))

  Configs that differed only in `extra_options` used to be deduplicated and could reuse a stale autotuning record. Configs with non-empty `extra_options` now get new autotune cache keys. Values that cannot be JSON-encoded with string keys raise when Inductor hashes the config: `TypeError: Triton Config.extra_options cannot be serialized with sorted JSON keys. Use JSON-serializable values and string dictionary keys.` Use string keys and JSON-serializable values.

  Version 2.15:
  ```python
  >>> from torch._inductor.runtime.runtime_utils import triton_config_to_hashable
  >>> cfg.extra_options = {"opt": object()}  # cfg is a triton.Config
  >>> triton_config_to_hashable(cfg)  # extra_options ignored
  (('XBLOCK', 16), ('num_warps', 4), ('num_stages', 1))
  ```

  Version 2.16:
  ```python
  >>> triton_config_to_hashable(cfg)
  TypeError: Triton Config.extra_options cannot be serialized with sorted JSON keys. Use JSON-serializable values and string dictionary keys.
  ```
  <!-- REVIEW: Confirm users reach this (user triton.autotune configs, out-of-tree backends); else move to bug fixes. Ran on CPU with a stand-in config. -->
### deprecation
- Deprecate the CUTLASS options under `torch._inductor.config.cuda` and `torch._inductor.config.xpu`; set them on `torch._inductor.config.cutlass` instead ([#204027](https://github.com/pytorch/pytorch/pull/204027))

  The `cuda` and `xpu` copies were independent of `config.cutlass`; they are now aliases of it and emit a `FutureWarning` such as `torch._inductor.config.cuda.cutlass_max_profiling_configs is deprecated and use cutlass.cutlass_max_profiling_configs instead.` On XPU builds, `cutlass.cutlass_dir` now defaults to `third_party/sycl-tla`.

  Version 2.15:
  ```python
  >>> torch._inductor.config.cuda.cutlass_max_profiling_configs = 2
  >>> torch._inductor.config.cutlass.cutlass_max_profiling_configs
  None
  ```

  Version 2.16:
  ```python
  >>> torch._inductor.config.cutlass.cutlass_max_profiling_configs = 2
  ```
- Deprecate setting the `batch_linear_lhs` fusion in `torch._inductor.config.pre_grad_fusion_options`; set it in `post_grad_fusion_options` ([#201951](https://github.com/pytorch/pytorch/pull/201951))

  The fusion now runs after the joint graph is built. A `pre_grad_fusion_options` entry still works but logs `Fusion option batch_linear_lhs is post-grad; running it post grad. Move it from pre_grad_fusion_options to post_grad_fusion_options.` In 2.15 the post-grad key raised `KeyError: 'batch_linear_lhs'`.

  Version 2.15:
  ```python
  torch._inductor.config.pre_grad_fusion_options = {"batch_linear_lhs": {}}
  ```

  Version 2.16:
  ```python
  torch._inductor.config.post_grad_fusion_options = {"batch_linear_lhs": {}}
  ```
### new features
- Add experimental FlyDSL FlexAttention forward and backward backends for ROCm gfx950, selected with `flex_attention(..., kernel_options={"BACKEND": "FLYDSL"})`; the default `"AUTO"` backend never picks them ([#194309](https://github.com/pytorch/pytorch/pull/194309), [#193854](https://github.com/pytorch/pytorch/pull/193854))
### improvements
- Define Triton kernels in Inductor's generated Python wrapper as module-level `@triton.jit` functions instead of source strings, and emit only the imports the wrapper uses, so output code is easier to read and edit ([#200502](https://github.com/pytorch/pytorch/pull/200502), [#200518](https://github.com/pytorch/pytorch/pull/200518), [#200491](https://github.com/pytorch/pytorch/pull/200491), [#200492](https://github.com/pytorch/pytorch/pull/200492), [#200493](https://github.com/pytorch/pytorch/pull/200493), [#200494](https://github.com/pytorch/pytorch/pull/200494), [#200495](https://github.com/pytorch/pytorch/pull/200495), [#200496](https://github.com/pytorch/pytorch/pull/200496), [#200497](https://github.com/pytorch/pytorch/pull/200497), [#200499](https://github.com/pytorch/pytorch/pull/200499), [#200500](https://github.com/pytorch/pytorch/pull/200500), [#200501](https://github.com/pytorch/pytorch/pull/200501), [#200519](https://github.com/pytorch/pytorch/pull/200519), [#200520](https://github.com/pytorch/pytorch/pull/200520), [#200522](https://github.com/pytorch/pytorch/pull/200522))
  <!-- REVIEW: Tools that scrape `async_compile.triton(` from output code no longer find kernels; BC note? (not run: needs GPU) -->
- Support dynamic shapes in the NVGEMM backend for `mm`, `addmm`, `bmm`, NVFP4/MXFP8 scaled mm and grouped GEMM ([#206536](https://github.com/pytorch/pytorch/pull/206536), [#200458](https://github.com/pytorch/pytorch/pull/200458))
- Let `torch.compiler.precompile` artifacts serve without compiling by freezing their Triton and C++ kernels ([#198788](https://github.com/pytorch/pytorch/pull/198788), [#198952](https://github.com/pytorch/pytorch/pull/198952), [#198954](https://github.com/pytorch/pytorch/pull/198954), [#198955](https://github.com/pytorch/pytorch/pull/198955), [#202254](https://github.com/pytorch/pytorch/pull/202254))
- Add Inductor configs `max_autotune_gemm_min_sms` (GEMM templates on GPUs with few SMs), `max_autotune_reduction`, `avoid_modular_indexing`, `avoid_32bit_indexing_guards`, `reinplace_whenever_possible`, `reorder_for_peak_memory_preserve_collective_order`, and `cpp.extra_cflags`/`cpp.extra_ldflags` ([#201583](https://github.com/pytorch/pytorch/pull/201583), [#205532](https://github.com/pytorch/pytorch/pull/205532), [#203527](https://github.com/pytorch/pytorch/pull/203527), [#200811](https://github.com/pytorch/pytorch/pull/200811), [#205356](https://github.com/pytorch/pytorch/pull/205356), [#205256](https://github.com/pytorch/pytorch/pull/205256), [#205594](https://github.com/pytorch/pytorch/pull/205594))
- Make deterministic and `batch_invariant` results independent of autotuned block sizes, and add `triton.enable_fp_fusion` ([#204322](https://github.com/pytorch/pytorch/pull/204322), [#202218](https://github.com/pytorch/pytorch/pull/202218))
- Match eager bitwise for `sigmoid`, `relu` and float-to-small-integer casts under `numerics="strict"` on NVIDIA GPUs ([#199778](https://github.com/pytorch/pytorch/pull/199778), [#199788](https://github.com/pytorch/pytorch/pull/199788), [#199840](https://github.com/pytorch/pytorch/pull/199840))
- Allow `combo_kernels`, `max_autotune_pointwise` and `max_autotune_gemm` in `torch.compiler.nested_compile_region` config patches ([#203530](https://github.com/pytorch/pytorch/pull/203530), [#205099](https://github.com/pytorch/pytorch/pull/205099))
- Cache FX graphs that contain ordered effectful custom ops (`with_effects`) ([#200187](https://github.com/pytorch/pytorch/pull/200187))
- Add lowerings for `adaptive_avg_pool2d` backward and, on every backend including CPU, for jagged/padded-dense conversions ([#201075](https://github.com/pytorch/pytorch/pull/201075), [#197806](https://github.com/pytorch/pytorch/pull/197806))
- Enable the B2B GEMM pass, `pad_mm` and the flex decoding split-KV heuristic on non-CUDA devices ([#204568](https://github.com/pytorch/pytorch/pull/204568), [#196260](https://github.com/pytorch/pytorch/pull/196260), [#196736](https://github.com/pytorch/pytorch/pull/196736))
- Support flex GEMM on SM110 and add the Radeon PRO W7900 and GB300 Max-Q to Inductor's device table ([#200432](https://github.com/pytorch/pytorch/pull/200432), [#198483](https://github.com/pytorch/pytorch/pull/198483), [#199952](https://github.com/pytorch/pytorch/pull/199952))
- Add FlyDSL MXFP8 grouped GEMM choices for `F.scaled_grouped_mm` on ROCm gfx950, and keep the Triton `mm` template when decompose-K is on ([#198845](https://github.com/pytorch/pytorch/pull/198845), [#196883](https://github.com/pytorch/pytorch/pull/196883), [#198621](https://github.com/pytorch/pytorch/pull/198621))
- Add Triton as a decompose-K partial-BMM backend (`triton.decompose_k_bmm_backends`) ([#195776](https://github.com/pytorch/pytorch/pull/195776))
- Include the default persistent-reduction config in the max-autotune search ([#194887](https://github.com/pytorch/pytorch/pull/194887))
- Apply Conv-BN eval fusion to convolutions with string `padding` ([#206601](https://github.com/pytorch/pytorch/pull/206601))
- Support `triton.enable_pdl` in the static Triton launcher ([#202126](https://github.com/pytorch/pytorch/pull/202126))
- Add module and weight names to provenance `kernel_information.json`, and the kernel name to `nan_asserts` failures ([#204539](https://github.com/pytorch/pytorch/pull/204539), [#204043](https://github.com/pytorch/pytorch/pull/204043))
- Make `backend="cudagraphs"` skip graphs with CPU nodes instead of failing; `override_cudagraphs(fwd=True)` now only warns under `cpp_wrapper`, `fx_wrapper` or AOT ([#203410](https://github.com/pytorch/pytorch/pull/203410))
  <!-- REVIEW: Is the override_cudagraphs(fwd=True) change under cpp_wrapper/fx_wrapper/AOT a fix or a bc breaking change? -->
- Support pointwise and reduction tiling over more than three dimensions with `torch._inductor.config.triton.max_tiles > 3` (default unchanged) ([#204324](https://github.com/pytorch/pytorch/pull/204324))
- Add `torch._inductor.config.trace.provenance_profiler_markers` (`TORCHINDUCTOR_PROVENANCE_PROFILER_MARKERS=1`) to emit a profiler event tying each kernel launch to its provenance debug handle ([#200378](https://github.com/pytorch/pytorch/pull/200378))
### bug fixes
- Fix wrong results from `addmm`/`baddbmm` with NaN bias and `beta=0` or non-default `alpha`/`beta`, and `addmm` failing with `out_dtype` ([#196600](https://github.com/pytorch/pytorch/pull/196600), [#196588](https://github.com/pytorch/pytorch/pull/196588), [#199811](https://github.com/pytorch/pytorch/pull/199811), [#200194](https://github.com/pytorch/pytorch/pull/200194))
- Fix FlexAttention wrong GQA decoding results, nested captured-index backward errors, faults and compile failures on SM 10.x/12.x, and CPU crashes with view inputs ([#201328](https://github.com/pytorch/pytorch/pull/201328), [#201329](https://github.com/pytorch/pytorch/pull/201329), [#185916](https://github.com/pytorch/pytorch/pull/185916), [#200725](https://github.com/pytorch/pytorch/pull/200725), [#198228](https://github.com/pytorch/pytorch/pull/198228), [#202123](https://github.com/pytorch/pytorch/pull/202123), [#199540](https://github.com/pytorch/pytorch/pull/199540))
- Fix CUDA graph bugs under `mode="reduce-overhead"`, graph partitioning and `override_cudagraphs`: `NameError`s, CPU outputs moved to CUDA, cache-hit assertions, uninitialized `torch.cat` output and dropped input asserts ([#199171](https://github.com/pytorch/pytorch/pull/199171), [#199007](https://github.com/pytorch/pytorch/pull/199007), [#202857](https://github.com/pytorch/pytorch/pull/202857), [#206159](https://github.com/pytorch/pytorch/pull/206159), [#202419](https://github.com/pytorch/pytorch/pull/202419), [#202858](https://github.com/pytorch/pytorch/pull/202858), [#200865](https://github.com/pytorch/pytorch/pull/200865), [#203579](https://github.com/pytorch/pytorch/pull/203579))
- Fix user-defined Triton kernels losing `reset_to_zero`, `restore_value`, `maxnreg`, `ctas_per_cga` and helper `@triton.jit` options, and mishandling `NamedTuple` constexprs, defaulted parameters and aliased arguments ([#200358](https://github.com/pytorch/pytorch/pull/200358), [#199849](https://github.com/pytorch/pytorch/pull/199849), [#203285](https://github.com/pytorch/pytorch/pull/203285), [#190885](https://github.com/pytorch/pytorch/pull/190885), [#192531](https://github.com/pytorch/pytorch/pull/192531), [#204483](https://github.com/pytorch/pytorch/pull/204483), [#203282](https://github.com/pytorch/pytorch/pull/203282))
- Fix max-autotune errors and wrong picks with negative-offset views, extern fallbacks, MI300X epilogues, CUDA graph and XPU timings, and sample inputs ([#200911](https://github.com/pytorch/pytorch/pull/200911), [#205680](https://github.com/pytorch/pytorch/pull/205680), [#204152](https://github.com/pytorch/pytorch/pull/204152), [#200460](https://github.com/pytorch/pytorch/pull/200460), [#202521](https://github.com/pytorch/pytorch/pull/202521), [#201258](https://github.com/pytorch/pytorch/pull/201258), [#202161](https://github.com/pytorch/pytorch/pull/202161))
- Fix silently wrong results from mutation and aliasing: views read after a mutation, reinplacing, `inplace_buffers`, duplicate outputs, CPU scatter fusion, `torch.cat` view reuse and `resize` ([#198104](https://github.com/pytorch/pytorch/pull/198104), [#205354](https://github.com/pytorch/pytorch/pull/205354), [#205499](https://github.com/pytorch/pytorch/pull/205499), [#203433](https://github.com/pytorch/pytorch/pull/203433), [#203784](https://github.com/pytorch/pytorch/pull/203784), [#206294](https://github.com/pytorch/pytorch/pull/206294), [#204633](https://github.com/pytorch/pytorch/pull/204633))
- Fix numerical errors: Triton min-int floor division, truncated float64 constants, symbolic `torch.full`, scalar rounding, fp16 reductions, prologue NaNs and long-K `decompose_k` (new `triton.decompose_k_max_k_per_split`) ([#198598](https://github.com/pytorch/pytorch/pull/198598), [#203235](https://github.com/pytorch/pytorch/pull/203235), [#196571](https://github.com/pytorch/pytorch/pull/196571), [#203999](https://github.com/pytorch/pytorch/pull/203999), [#201713](https://github.com/pytorch/pytorch/pull/201713), [#207031](https://github.com/pytorch/pytorch/pull/207031), [#200073](https://github.com/pytorch/pytorch/pull/200073), [#205373](https://github.com/pytorch/pytorch/pull/205373), [#204894](https://github.com/pytorch/pytorch/pull/204894))
- Fix dynamic-shape compile failures in `ModularIndexing` (including a 2.15 regression), the pattern matcher, slices, persistent TMA matmul, `libdevice.floor`, `scan`/`map`, memory pools and FLOP estimation ([#204784](https://github.com/pytorch/pytorch/pull/204784), [#200418](https://github.com/pytorch/pytorch/pull/200418), [#200303](https://github.com/pytorch/pytorch/pull/200303), [#201763](https://github.com/pytorch/pytorch/pull/201763), [#201920](https://github.com/pytorch/pytorch/pull/201920), [#203406](https://github.com/pytorch/pytorch/pull/203406), [#205884](https://github.com/pytorch/pytorch/pull/205884), [#206148](https://github.com/pytorch/pytorch/pull/206148), [#201484](https://github.com/pytorch/pytorch/pull/201484), [#201510](https://github.com/pytorch/pytorch/pull/201510), [#200809](https://github.com/pytorch/pytorch/pull/200809), [#201054](https://github.com/pytorch/pytorch/pull/201054))
- Fix compile errors for positional-argument `add`/`sub`/`var`, 0-d `scatter`, zero-scale attention, tensorless `nested_compile_region`, `float8_e8m0fnu`, the `MultiheadAttention` fast path, grouped fp16 bitcasts and MPS `torch.roll` ([#200978](https://github.com/pytorch/pytorch/pull/200978), [#203564](https://github.com/pytorch/pytorch/pull/203564), [#200310](https://github.com/pytorch/pytorch/pull/200310), [#203330](https://github.com/pytorch/pytorch/pull/203330), [#201151](https://github.com/pytorch/pytorch/pull/201151), [#195817](https://github.com/pytorch/pytorch/pull/195817), [#202041](https://github.com/pytorch/pytorch/pull/202041), [#200463](https://github.com/pytorch/pytorch/pull/200463), [#206471](https://github.com/pytorch/pytorch/pull/206471))
- Raise eager's error for out-of-domain `binary_cross_entropy` inputs, and fix 0-d CPU tensors fused into GPU kernels ([#200512](https://github.com/pytorch/pytorch/pull/200512), [#203407](https://github.com/pytorch/pytorch/pull/203407))
- Fix C++ backend fusion errors, FP16/BF16 two-output reductions, GCC 15 on Apple M4, clang++ 21 headers and intermittent `cannot execute 'cc1plus'` ([#197155](https://github.com/pytorch/pytorch/pull/197155), [#196639](https://github.com/pytorch/pytorch/pull/196639), [#206139](https://github.com/pytorch/pytorch/pull/206139), [#200041](https://github.com/pytorch/pytorch/pull/200041), [#200061](https://github.com/pytorch/pytorch/pull/200061), [#204629](https://github.com/pytorch/pytorch/pull/204629))
- Fix races and wrong results with programmatic dependent launch (`triton.enable_pdl`) ([#199445](https://github.com/pytorch/pytorch/pull/199445), [#199404](https://github.com/pytorch/pytorch/pull/199404), [#199812](https://github.com/pytorch/pytorch/pull/199812), [#202140](https://github.com/pytorch/pytorch/pull/202140))
- Fix ROCm wrong results in CK `_scaled_mm`, `addmm` and conv-transpose, FlyDSL GEMM and negative-offset inputs, plus RDNA heuristics, dropped AMD compiler options and Origami overrides ([#202816](https://github.com/pytorch/pytorch/pull/202816), [#200195](https://github.com/pytorch/pytorch/pull/200195), [#201472](https://github.com/pytorch/pytorch/pull/201472), [#202203](https://github.com/pytorch/pytorch/pull/202203), [#196115](https://github.com/pytorch/pytorch/pull/196115), [#198349](https://github.com/pytorch/pytorch/pull/198349), [#198195](https://github.com/pytorch/pytorch/pull/198195), [#198194](https://github.com/pytorch/pytorch/pull/198194), [#201352](https://github.com/pytorch/pytorch/pull/201352), [#201282](https://github.com/pytorch/pytorch/pull/201282), [#203865](https://github.com/pytorch/pytorch/pull/203865))
- Fix NVGEMM, CuTeDSL, QuACK and CUTLASS GEMM failures on newer NVIDIA GPUs, oversized shared memory or tensor memory, and uncompilable Blackwell TMA configs ([#199514](https://github.com/pytorch/pytorch/pull/199514), [#201665](https://github.com/pytorch/pytorch/pull/201665), [#206035](https://github.com/pytorch/pytorch/pull/206035), [#199321](https://github.com/pytorch/pytorch/pull/199321), [#200710](https://github.com/pytorch/pytorch/pull/200710), [#205809](https://github.com/pytorch/pytorch/pull/205809), [#199309](https://github.com/pytorch/pytorch/pull/199309), [#201773](https://github.com/pytorch/pytorch/pull/201773), [#196769](https://github.com/pytorch/pytorch/pull/196769))
  <!-- REVIEW: #201773 (tensor-memory check) cites only an internal link; confirm its symptom. -->
- Follow `torch.backends.cudnn.conv.fp32_precision` for TF32 in Triton convolution templates ([#201774](https://github.com/pytorch/pytorch/pull/201774))
- Fix compiled `conv2d` backward `grad_input` strides differing from eager ([#198120](https://github.com/pytorch/pytorch/pull/198120))
- Fix wrong results from GEMM prologue fusion, `triton.multi_kernel` name reuse and `remove_noop_ops` at storage offsets ([#199329](https://github.com/pytorch/pytorch/pull/199329), [#200214](https://github.com/pytorch/pytorch/pull/200214), [#202409](https://github.com/pytorch/pytorch/pull/202409))
- Fix compiled graphs, gradients and frozen weights staying alive after compilation ([#200167](https://github.com/pytorch/pytorch/pull/200167), [#200103](https://github.com/pytorch/pytorch/pull/200103), [#200216](https://github.com/pytorch/pytorch/pull/200216))
- Fix corrupted gradients in `torch.cond` backward and autotuned subgraphs ([#192840](https://github.com/pytorch/pytorch/pull/192840))
- Fix `Input tensor must have contiguous last dimension` from compiled flash attention ([#202297](https://github.com/pytorch/pytorch/pull/202297))
- Fix `batch_linear_lhs` miscompiling around `as_strided` views and aliased outputs ([#202137](https://github.com/pytorch/pytorch/pull/202137), [#201534](https://github.com/pytorch/pytorch/pull/201534))
- Fix the `triton.native_matmul` lowering with `out_dtype`, `alpha=0` and mm/bmm fusion ([#204025](https://github.com/pytorch/pytorch/pull/204025))
- Fix the B2B GEMM pass using TF32, forcing FP16 outputs and failing with dynamic shapes ([#204697](https://github.com/pytorch/pytorch/pull/204697), [#189675](https://github.com/pytorch/pytorch/pull/189675))
- Fix reinplaced scatters running on the default stream instead of the current stream ([#205925](https://github.com/pytorch/pytorch/pull/205925))
- Fix collective bucketing accepting plans that create graph cycles ([#199485](https://github.com/pytorch/pytorch/pull/199485))
- Fix `Cubin file saved by TritonBundler not found` when rebuilding a static launcher ([#200459](https://github.com/pytorch/pytorch/pull/200459))
- Fix the FLOP counter and partitioned-scatter memory budget on XPU ([#197328](https://github.com/pytorch/pytorch/pull/197328), [#195533](https://github.com/pytorch/pytorch/pull/195533))
- Keep Inductor deterministic mode on after the first compiled frame; `torch.set_deterministic_debug_mode("warn")` and `"error"` now enable it ([#204320](https://github.com/pytorch/pytorch/pull/204320))
  <!-- REVIEW: Does the `set_deterministic_debug_mode` change need a bc breaking entry? -->
- Fix split scans (such as a long-row `cumsum`) failing to compile in Triton with int64 indexing ([#206669](https://github.com/pytorch/pytorch/pull/206669))
- Fix out-of-bounds `as_strided` in compile-time autotuning with unbacked symbols by giving related size hints consistent values ([#200904](https://github.com/pytorch/pytorch/pull/200904))
- Fix the reinplacing pass analyzing later candidates with stale aliasing and layout metadata ([#205353](https://github.com/pytorch/pytorch/pull/205353))
- Cap the number of dynamic-shape sub-kernels per combo kernel, fixing `RecursionError` and very long compiles for large dynamic `torch.cat` ([#205934](https://github.com/pytorch/pytorch/pull/205934))
### performance
- Reduce compile time on large graphs in kernel metadata caching, index simplification, fusion, reinplacing and template precompilation ([#200953](https://github.com/pytorch/pytorch/pull/200953), [#200984](https://github.com/pytorch/pytorch/pull/200984), [#201084](https://github.com/pytorch/pytorch/pull/201084), [#201092](https://github.com/pytorch/pytorch/pull/201092), [#195515](https://github.com/pytorch/pytorch/pull/195515), [#204337](https://github.com/pytorch/pytorch/pull/204337), [#205352](https://github.com/pytorch/pytorch/pull/205352), [#203166](https://github.com/pytorch/pytorch/pull/203166))
- Fuse epilogue-only template inputs, shared-kernel template fusions, fixed-lane reduction consumers, padded-row producers and native matmul row reductions ([#200591](https://github.com/pytorch/pytorch/pull/200591), [#200211](https://github.com/pytorch/pytorch/pull/200211), [#200462](https://github.com/pytorch/pytorch/pull/200462), [#200464](https://github.com/pytorch/pytorch/pull/200464), [#200465](https://github.com/pytorch/pytorch/pull/200465), [#200466](https://github.com/pytorch/pytorch/pull/200466), [#193292](https://github.com/pytorch/pytorch/pull/193292))
- Speed up reductions and combo kernels, and add opt-in `triton.split_reductions_as_grid` and `triton.sm100_outer_reduction_r0_block_8` ([#200739](https://github.com/pytorch/pytorch/pull/200739), [#200699](https://github.com/pytorch/pytorch/pull/200699), [#200700](https://github.com/pytorch/pytorch/pull/200700), [#201073](https://github.com/pytorch/pytorch/pull/201073), [#204321](https://github.com/pytorch/pytorch/pull/204321), [#199195](https://github.com/pytorch/pytorch/pull/199195), [#184946](https://github.com/pytorch/pytorch/pull/184946), [#204114](https://github.com/pytorch/pytorch/pull/204114))
- Remove redundant `cat`/`split`, `slice`/`slice_scatter`, precision casts, dtype conversions and buffer copies, and restore the pointwise `cat` lowering ([#196943](https://github.com/pytorch/pytorch/pull/196943), [#201746](https://github.com/pytorch/pytorch/pull/201746), [#198296](https://github.com/pytorch/pytorch/pull/198296), [#196777](https://github.com/pytorch/pytorch/pull/196777), [#203888](https://github.com/pytorch/pytorch/pull/203888), [#194859](https://github.com/pytorch/pytorch/pull/194859))
- Extend partitioned scatter to `index_add`, `scatter_add`, `scatter_reduce` and `index_put`, and add `reinplace_scatter_chain_threshold` ([#194078](https://github.com/pytorch/pytorch/pull/194078), [#204118](https://github.com/pytorch/pytorch/pull/204118))
- Realize expensive producers of wide broadcasts, and hoist size-only `FloorDiv` out of kernel indexing ([#202772](https://github.com/pytorch/pytorch/pull/202772), [#205053](https://github.com/pytorch/pytorch/pull/205053))
- Speed up NVIDIA GEMMs with Blackwell templates on Jetson Thor, new configs, dynamic-shape host-side TMA and less QuACK overhead ([#202001](https://github.com/pytorch/pytorch/pull/202001), [#199864](https://github.com/pytorch/pytorch/pull/199864), [#199040](https://github.com/pytorch/pytorch/pull/199040), [#202612](https://github.com/pytorch/pytorch/pull/202612), [#194414](https://github.com/pytorch/pytorch/pull/194414), [#199846](https://github.com/pytorch/pytorch/pull/199846))
- Speed up FlexAttention on ROCm with XCC remapping (`NUM_XCCS`) and Origami configs, and prune ROCm GEMM autotuning configs ([#204453](https://github.com/pytorch/pytorch/pull/204453), [#196714](https://github.com/pytorch/pytorch/pull/196714), [#191628](https://github.com/pytorch/pytorch/pull/191628))
- Clamp out-of-range FlexAttention captured-buffer indices instead of wrapping them ([#204156](https://github.com/pytorch/pytorch/pull/204156))
- Reduce Triton launch overhead on XPU and under the profiler, and add Triton mm templates for Intel Xe2+ ([#200916](https://github.com/pytorch/pytorch/pull/200916), [#203702](https://github.com/pytorch/pytorch/pull/203702), [#200893](https://github.com/pytorch/pytorch/pull/200893))
- Add opt-in C++ backend flags (`cpp.sqrt_without_errno`, `cpp.simd_horizontal_reduction`, `cpp.force_inline_welford`, `cpp.vec_exp_u20`, `cpp.enable_cpu_flash_attention_decomposition`) ([#203519](https://github.com/pytorch/pytorch/pull/203519), [#203835](https://github.com/pytorch/pytorch/pull/203835), [#204139](https://github.com/pytorch/pytorch/pull/204139), [#204290](https://github.com/pytorch/pytorch/pull/204290), [#203978](https://github.com/pytorch/pytorch/pull/203978))
- Fuse the `mul(scale)` masked SDPA pattern, and speed up `max_pool2d_with_indices_backward` ([#202595](https://github.com/pytorch/pytorch/pull/202595), [#195124](https://github.com/pytorch/pytorch/pull/195124))
- Use reciprocal multiplies in CuTeDSL code, and pool unbacked-size buffers in memory planning ([#201085](https://github.com/pytorch/pytorch/pull/201085), [#206323](https://github.com/pytorch/pytorch/pull/206323))
- Speed up compiled `torch.topk` on CUDA for `k` up to 16 over last-dim rows of up to 1024 elements by decomposing it into fused argmax rounds; with ties, index order can differ from eager ([#200740](https://github.com/pytorch/pytorch/pull/200740))
### docs
- Clarify when to use `torch.library.wrap_triton` with `triton_op` ([#204238](https://github.com/pytorch/pytorch/pull/204238))
### devs
- Let out-of-tree backends use the static Triton launcher, GPU autotuning benchmarks and custom driver setup ([#196952](https://github.com/pytorch/pytorch/pull/196952), [#199806](https://github.com/pytorch/pytorch/pull/199806), [#200982](https://github.com/pytorch/pytorch/pull/200982))
- Document post-grad FX pass invariants ([#200690](https://github.com/pytorch/pytorch/pull/200690))
- Add the `InductorChoices.multi_template_fusion_decision` hook ([#202668](https://github.com/pytorch/pytorch/pull/202668))
- Fix `TemplateBuffer.build_multi_outputs` for external template backends such as Helion ([#205348](https://github.com/pytorch/pytorch/pull/205348))
- Rename Inductor's Z tiling axis to `z0_` and `ZBLOCK` to `Z0_BLOCK`; out-of-tree backends must update `size_hints["z"]`, `znumel` and `ZBLOCK` references ([#204273](https://github.com/pytorch/pytorch/pull/204273))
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
- Revert Inductor cache-key prefetching at `torch.compile()` time; the change was already reverted on release/2.15, so 2.15.0 never had it ([#202167](https://github.com/pytorch/pytorch/pull/202167))
- `TritonBundler`/`FxGraphCache` refactor stack, reverted by #205930 before the cut; no net change ([#205784](https://github.com/pytorch/pytorch/pull/205784), [#205785](https://github.com/pytorch/pytorch/pull/205785), [#205786](https://github.com/pytorch/pytorch/pull/205786), [#205930](https://github.com/pytorch/pytorch/pull/205930))
### security
- Parse compiler bisector state files with `ast.literal_eval` instead of `eval`, so a state file can no longer execute code ([#205235](https://github.com/pytorch/pytorch/pull/205235))
  <!-- REVIEW: Hardening with no known exploit; security or improvements? -->
