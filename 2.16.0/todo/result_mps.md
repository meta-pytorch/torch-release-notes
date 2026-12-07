
# Release notes worksheet: mps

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

## mps
### bc breaking
- Several MPS ops now reject the dtypes that CPU and CUDA reject ([#201260](https://github.com/pytorch/pytorch/pull/201260), [#202601](https://github.com/pytorch/pytorch/pull/202601), [#202942](https://github.com/pytorch/pytorch/pull/202942))

  MPS accepted dtypes that no other backend implements: `bool` for `threshold`; integer and `bool` inputs for `silu`, `huber_loss` and `lerp`; complex inputs for `huber_loss`; `bool`, `complex32` and `uint16`/`uint32`/`uint64` for `dot` and `vdot`; and `int32`, `int16`, `int8`, `uint8` and `bool` for `avg_pool2d_backward` (reachable only by calling the op directly). These inputs now raise the same `NotImplementedError` as on CPU and CUDA, for example `"silu_mps" not implemented for 'Int'`, `"threshold_mps" not implemented for 'Bool'`, `"huber_mps" not implemented for 'Int'`, `"lerp_mps" not implemented for 'Int'` or `"dot" not implemented for 'Bool'`. To keep the old results, cast the inputs to a floating-point dtype first and cast the result back.

  Version 2.15:
  ```python
  >>> torch.nn.functional.silu(torch.ones(3, dtype=torch.int32, device="mps"))
  tensor([0, 0, 0], device='mps:0', dtype=torch.int32)
  ```

  Version 2.16:
  ```python
  >>> torch.nn.functional.silu(torch.ones(3, dtype=torch.int32, device="mps"))
  NotImplementedError: "silu_mps" not implemented for 'Int'
  >>> torch.nn.functional.silu(torch.ones(3, dtype=torch.int32, device="mps").float())
  tensor([0.7311, 0.7311, 0.7311], device='mps:0')
  ```
  <!-- REVIEW: The examples need an MPS device and were not run; the 2.16 error text comes from the merged diff and the 2.15 output (integer silu result) is a guess. Confirm both on a Mac. -->
- `masked_scatter_` and `masked_scatter` now require a `bool` mask on MPS and for meta and fake tensors ([#201375](https://github.com/pytorch/pytorch/pull/201375))

  CPU and CUDA already rejected `uint8` masks. MPS and the meta kernel accepted them, so `device="meta"` code, FakeTensor shape propagation, and `torch.compile`/`torch.export` tracing succeeded on a `uint8` mask. These now raise `RuntimeError: masked_scatter_ only supports boolean masks, but got mask with dtype torch.uint8` at trace time. On MPS, an empty input with a non-`bool` mask (for example `float`) also raises instead of returning. Convert the mask with `mask.bool()`.

  Version 2.15:
  ```python
  >>> x = torch.zeros(4, device="meta")
  >>> m = torch.tensor([1, 0, 1, 0], dtype=torch.uint8, device="meta")
  >>> x.masked_scatter(m, torch.ones(4, device="meta")).shape
  torch.Size([4])
  ```

  Version 2.16:
  ```python
  >>> x.masked_scatter(m, torch.ones(4, device="meta")).shape
  RuntimeError: masked_scatter_ only supports boolean masks, but got mask with dtype torch.uint8
  >>> x.masked_scatter(m.bool(), torch.ones(4, device="meta")).shape
  torch.Size([4])
  ```
  <!-- REVIEW: The meta-device example was run on 2.15 and 2.16; the MPS half of the change needs a Mac and was not run. -->
- `scaled_dot_product_attention` on MPS now reports its fused Metal kernels as the memory-efficient attention backend, so `sdpa_kernel(SDPBackend.MATH)` runs the real math implementation; use `SDPBackend.EFFICIENT_ATTENTION` (or `FLASH_ATTENTION`) to select the Metal kernels. The global backend toggles now apply to MPS as on CUDA, and higher-order autograd through the default path now raises, as for CUDA memory-efficient attention ([#202957](https://github.com/pytorch/pytorch/pull/202957))
  <!-- REVIEW: label release notes: mps and topic: bc breaking; REVIEW: needs a before/after example run on macOS, which this node cannot do -->
### deprecation
### new features
- Add `torch.linalg.eig` and `torch.linalg.eigvals` on MPS ([#201244](https://github.com/pytorch/pytorch/pull/201244))
- Support MXFP8 and NVFP4 in `torch.nn.functional.scaled_mm` on MPS, and add `torch.nn.functional.scaled_grouped_mm` on MPS for row-wise and tensor-wise fp8, MXFP8 and NVFP4 scaling ([#205758](https://github.com/pytorch/pytorch/pull/205758), [#205759](https://github.com/pytorch/pytorch/pull/205759), [#206066](https://github.com/pytorch/pytorch/pull/206066), [#206519](https://github.com/pytorch/pytorch/pull/206519))
- Add `torch.float8_e8m0fnu` and `torch.float4_e2m1fn_x2` on MPS for copies, `eq`/`ne` and `fill`, plus `float8_e8m0fnu` casts to and from other dtypes ([#205690](https://github.com/pytorch/pytorch/pull/205690))
- Add `adaptive_avg_pool3d` (and `interpolate(mode="area")` on 5-D inputs) on MPS ([#201754](https://github.com/pytorch/pytorch/pull/201754))
### improvements
- Add MPS support for `torch.special.legendre_polynomial_p`, `torch.special.airy_ai` and the `segment_reduce` forward pass, including in `torch.compile` ([#195226](https://github.com/pytorch/pytorch/pull/195226), [#195264](https://github.com/pytorch/pytorch/pull/195264), [#197014](https://github.com/pytorch/pytorch/pull/197014))
- Support `float8_e4m3fn` and `float8_e8m0fnu` tensors in `torch.compile` on MPS, which failed with `KeyError: torch.float8_e4m3fn` ([#206056](https://github.com/pytorch/pytorch/pull/206056))
- Support input sizes that are not multiples of the output size (and mixed up- and downsampling) in MPS `adaptive_avg_pool1d`/`adaptive_avg_pool2d`, which raised `input sizes must be divisible by output sizes` ([#201751](https://github.com/pytorch/pytorch/pull/201751))
- Support tensors that need 64-bit indexing in MPS `linalg.cross` ([#203938](https://github.com/pytorch/pytorch/pull/203938))
- Add deterministic MPS implementations of `scatter_reduce`, `index_reduce`, `grid_sample` backward, max/avg pooling backward and `interpolate` backward, used under `torch.use_deterministic_algorithms(True)` ([#197506](https://github.com/pytorch/pytorch/pull/197506))
- Run `nn.LSTM` in lower precision under `torch.autocast("mps")`, as on CUDA ([#204653](https://github.com/pytorch/pytorch/pull/204653))
  <!-- REVIEW: Under MPS autocast, `nn.LSTM` outputs now come back in `float16` instead of the input dtype; decide whether this belongs under bc breaking. -->
- Add `torch.mps.Stream.query()` and a `device` argument to `torch.mps.Stream` ([#204528](https://github.com/pytorch/pytorch/pull/204528), [#203622](https://github.com/pytorch/pytorch/pull/203622))
- Support non-default streams in `torch.mps.Event.record()` and `torch.mps.Event.wait()`, and add their optional `stream` argument to match CUDA ([#194111](https://github.com/pytorch/pytorch/pull/194111))
- Add `torch.backends.mps.is_mpp_available()` to report whether the GPU supports Metal Performance Primitives ([#206525](https://github.com/pytorch/pytorch/pull/206525))
- Add the `mps_large_alloc_threshold_mb` setting to `PYTORCH_ALLOC_CONF`, which gives allocations at or above the threshold a right-sized heap instead of reserving a shared 1 GiB heap ([#188804](https://github.com/pytorch/pytorch/pull/188804))
- Shrink the macOS `libtorch_cpu.dylib` by about 111 MiB by compiling only the shaders that need Metal 4 twice; other MPS shaders now target Metal 3.2 ([#197529](https://github.com/pytorch/pytorch/pull/197529))
- Name the quantity that overflowed in MPS size and index range errors (`value cannot be safely converted without overflow: <quantity>`), and reject negative values converted to unsigned types instead of wrapping them ([#201934](https://github.com/pytorch/pytorch/pull/201934))
- Support external template kernels (such as Helion) under `torch.compile` on MPS, which failed with `ValueError: substring not found` ([#204352](https://github.com/pytorch/pytorch/pull/204352))
- Use Metal argument buffers so fused MPS kernels can exceed Metal's buffer argument limit ([#202180](https://github.com/pytorch/pytorch/pull/202180))
### bug fixes
- Fix wrong numerics on MPS for complex `sqrt`, `log`/`log2`/`log10`/`log1p`, `asin`/`acos`/`asinh`/`acosh` (precision loss, overflow to `inf` or `nan` for large magnitudes, and wrong special values), `remainder` with large quotients or infinite divisors, `lerp` with infinite inputs, signed zeros in `relu`/`clamp`/`maximum`/`minimum`, NaN handling in `threshold`, and precision of `digamma`, `lgamma`, Bessel functions, `i0`/`i1` and `erfcx` ([#200736](https://github.com/pytorch/pytorch/pull/200736), [#200900](https://github.com/pytorch/pytorch/pull/200900), [#200902](https://github.com/pytorch/pytorch/pull/200902), [#201093](https://github.com/pytorch/pytorch/pull/201093), [#200267](https://github.com/pytorch/pytorch/pull/200267), [#193394](https://github.com/pytorch/pytorch/pull/193394), [#200929](https://github.com/pytorch/pytorch/pull/200929), [#200928](https://github.com/pytorch/pytorch/pull/200928), [#200952](https://github.com/pytorch/pytorch/pull/200952))
- Fix MPS `expm1` precision (up to ~2900 ulp error), `ELU`/`CELU`/`SELU` returning 0 for small negative inputs, `float16`/`bfloat16` `SELU` rounding, and cancellation in `SiLU` backward for positive inputs ([#202897](https://github.com/pytorch/pytorch/pull/202897), [#202904](https://github.com/pytorch/pytorch/pull/202904), [#202381](https://github.com/pytorch/pytorch/pull/202381))
- Propagate NaN on MPS in `max_pool1d`/`max_pool2d`/`max_pool3d` and adaptive max pooling forward, `index_reduce` with `amin`/`amax`, and fused `Adam`/`AdamW` with `amsgrad=True` ([#201756](https://github.com/pytorch/pytorch/pull/201756), [#202890](https://github.com/pytorch/pytorch/pull/202890))
- Fix silently wrong MPS convolutions: weight gradients of `conv1d`/`conv2d`/`conv3d`, and `conv2d`/`conv_transpose2d` forward and input gradients, for batch sizes above 65535, and depthwise `conv2d` with large filters ([#193577](https://github.com/pytorch/pytorch/pull/193577), [#206032](https://github.com/pytorch/pytorch/pull/206032), [#206266](https://github.com/pytorch/pytorch/pull/206266))
- Fix wrong MPS results in `avg_pool2d` backward for a `channels_last` input with a contiguous gradient, linear/bilinear/trilinear interpolation (upper neighbor off by one), cumulative ops (`cumsum`, `cumprod`, ...) over a size-1 dim with an unusual stride, `ctc_loss` backward for targets of 512 or more labels, pooling on large tensors, `addmv`/`mv` (crash on a cached graph with a different `beta`, NaN with `K == 0` and `alpha=inf`, errors on complex `alpha`/`beta`), and `unique_consecutive(dim=...)` truncating `int64` values above 2**31 ([#201750](https://github.com/pytorch/pytorch/pull/201750), [#202012](https://github.com/pytorch/pytorch/pull/202012), [#202879](https://github.com/pytorch/pytorch/pull/202879), [#203360](https://github.com/pytorch/pytorch/pull/203360), [#202223](https://github.com/pytorch/pytorch/pull/202223), [#202539](https://github.com/pytorch/pytorch/pull/202539), [#202743](https://github.com/pytorch/pytorch/pull/202743))
- Support reductions over MPS tensors with 2**32 or more elements, which raised `NotImplementedError` for `norm`, `std`/`var` and `prod` in 2.15, and fix silently wrong results or GPU hangs for reductions just below 2**32 elements ([#203591](https://github.com/pytorch/pytorch/pull/203591))
- Raise an error instead of silently returning wrong results, reading out of bounds or hanging the GPU when MPS `linalg.cross`, `masked_fill_`, `index_fill_`, `median`, `_int_mm` or `cdist` backward get inputs too large for 32-bit indexing ([#203937](https://github.com/pytorch/pytorch/pull/203937))
- Raise errors on MPS instead of silently returning bad results: `torch.OutOfMemoryError` when a command buffer committed by an MPSGraph op runs out of memory, `binary_cross_entropy` inputs or targets outside [0, 1] (including NaN), and `linalg.cross` with operands of different dtypes ([#200398](https://github.com/pytorch/pytorch/pull/200398), [#201437](https://github.com/pytorch/pytorch/pull/201437), [#201631](https://github.com/pytorch/pytorch/pull/201631))
- Raise clear errors on MPS instead of opaque Metal failures such as `Failed to create function state object`: `NotImplementedError` for `bool` `mm`/`addmm`/`bmm`/`baddbmm`/`addbmm`/`mv`/`addmv` and complex `searchsorted`/`bucketize`, and `input and weight must have the same dtype` for mixed-dtype `nn.functional.linear` ([#205718](https://github.com/pytorch/pytorch/pull/205718), [#191805](https://github.com/pytorch/pytorch/pull/191805), [#206515](https://github.com/pytorch/pytorch/pull/206515))
- Fix MPS-to-CPU copies into views at offsets that are not 4-byte aligned, which failed with `INTERNAL ASSERT FAILED ... Unaligned blit request`, and Metal validation errors for 1- and 2-byte dtype views at odd offsets ([#189967](https://github.com/pytorch/pytorch/pull/189967), [#200648](https://github.com/pytorch/pytorch/pull/200648))
- Fix a deadlock when an MPS sync point runs while a non-blocking copy from a NumPy array is being cleaned up ([#200052](https://github.com/pytorch/pytorch/pull/200052))
- Fix MPS graph and kernel cache key collisions that could silently run the wrong cached graph ([#187327](https://github.com/pytorch/pytorch/pull/187327))
- Fix `torch.compile` on MPS: compile failures for `x.any(dim) & y`, integer `torch.sign`, `float16`/`bfloat16` casts, and float powers of symbolic sizes under `dynamic=True` (such as Adam-style `1 - beta ** step`); results scaled by the reduction size when a reduction feeds `index_add`/`scatter_add`; precision of `expm1`, `log1p` and `float16` `log1p` near zero; and wrong dtypes from a `torch.autocast(enabled=False)` region inside a compiled function. Triton now also casts `bool` reductions back to `bool` ([#199767](https://github.com/pytorch/pytorch/pull/199767), [#200263](https://github.com/pytorch/pytorch/pull/200263), [#200559](https://github.com/pytorch/pytorch/pull/200559), [#206922](https://github.com/pytorch/pytorch/pull/206922), [#201460](https://github.com/pytorch/pytorch/pull/201460), [#201580](https://github.com/pytorch/pytorch/pull/201580), [#202422](https://github.com/pytorch/pytorch/pull/202422))
- Honor the `blocking` argument of `torch.Event`, which was accepted but ignored; C++ `c10::EventFlag` values are now bit flags that can be combined, such as `EventFlag::TIMING | EventFlag::BLOCKING` ([#189017](https://github.com/pytorch/pytorch/pull/189017))
  <!-- REVIEW: This change touches CUDA, XPU and MPS event code and may fit the accelerator area better; it carries only the mps label. -->
- Fix compiled `torch._assert_async` on MPS reporting an integer instead of its message ([#202211](https://github.com/pytorch/pytorch/pull/202211))
- Fix compiled MPS kernels over 2^32 elements silently writing only part of the output ([#202423](https://github.com/pytorch/pytorch/pull/202423))
### performance
- Move more MPS ops from MPSGraph to native Metal kernels: `scaled_dot_product_attention` for every head dim (about 2x geomean), `batch_norm` and `layer_norm` backward (up to 7x and 3.5x geomean), `batch_norm` forward, `LSTM` forward and backward, FFTs, `weight_norm` forward and backward, `avg_pool2d` forward, `max_pool2d` backward, `pixel_shuffle`/`pixel_unshuffle`, `repeat`, `addr`, `isin` (which no longer allocates an N x M mask), `unique(dim=...)`, `softmax`/`log_softmax` backward, `std_mean`/`var_mean`, `frac`, `signbit`, `logit`, `hardtanh` and `prelu` backward, and the `mse_loss`, `smooth_l1_loss`, `huber_loss` and `binary_cross_entropy` losses ([#201745](https://github.com/pytorch/pytorch/pull/201745), [#201765](https://github.com/pytorch/pytorch/pull/201765), [#201411](https://github.com/pytorch/pytorch/pull/201411), [#203392](https://github.com/pytorch/pytorch/pull/203392), [#203984](https://github.com/pytorch/pytorch/pull/203984), [#201361](https://github.com/pytorch/pytorch/pull/201361), [#203032](https://github.com/pytorch/pytorch/pull/203032), [#203033](https://github.com/pytorch/pytorch/pull/203033), [#203457](https://github.com/pytorch/pytorch/pull/203457), [#203458](https://github.com/pytorch/pytorch/pull/203458), [#203459](https://github.com/pytorch/pytorch/pull/203459), [#205399](https://github.com/pytorch/pytorch/pull/205399), [#202745](https://github.com/pytorch/pytorch/pull/202745), [#202746](https://github.com/pytorch/pytorch/pull/202746), [#202943](https://github.com/pytorch/pytorch/pull/202943), [#206683](https://github.com/pytorch/pytorch/pull/206683), [#201724](https://github.com/pytorch/pytorch/pull/201724), [#202121](https://github.com/pytorch/pytorch/pull/202121), [#203015](https://github.com/pytorch/pytorch/pull/203015), [#202930](https://github.com/pytorch/pytorch/pull/202930), [#202742](https://github.com/pytorch/pytorch/pull/202742), [#202662](https://github.com/pytorch/pytorch/pull/202662), [#202663](https://github.com/pytorch/pytorch/pull/202663), [#201310](https://github.com/pytorch/pytorch/pull/201310), [#201998](https://github.com/pytorch/pytorch/pull/201998), [#201999](https://github.com/pytorch/pytorch/pull/201999), [#202000](https://github.com/pytorch/pytorch/pull/202000), [#200791](https://github.com/pytorch/pytorch/pull/200791), [#202301](https://github.com/pytorch/pytorch/pull/202301), [#201351](https://github.com/pytorch/pytorch/pull/201351), [#202302](https://github.com/pytorch/pytorch/pull/202302), [#202541](https://github.com/pytorch/pytorch/pull/202541), [#202311](https://github.com/pytorch/pytorch/pull/202311), [#202542](https://github.com/pytorch/pytorch/pull/202542), [#202312](https://github.com/pytorch/pytorch/pull/202312), [#202630](https://github.com/pytorch/pytorch/pull/202630))
- Speed up MPS `scaled_dot_product_attention` for value head widths above 256 (up to 4.7x for compiled decode), and avoid materializing a broadcast attention mask per head in compiled `scaled_dot_product_attention` ([#206767](https://github.com/pytorch/pytorch/pull/206767), [#207064](https://github.com/pytorch/pytorch/pull/207064))
- Fix MPS slowdowns from earlier releases: `upsample_nearest`, `upsample_bilinear2d`, `upsample_bicubic2d`, antialiased and `upsample_linear1d` forward (up to 5.6x slower since 2.14), fused `Adam`/`AdamW` with `float16`/`bfloat16` parameters (1.5x slower since 2.13), and `softmax`/`log_softmax` over a short non-innermost dim (up to 3.9x slower since 2.15) ([#205038](https://github.com/pytorch/pytorch/pull/205038), [#205477](https://github.com/pytorch/pytorch/pull/205477), [#206239](https://github.com/pytorch/pytorch/pull/206239), [#206243](https://github.com/pytorch/pytorch/pull/206243))
- Speed up MPS elementwise kernels on strided, transposed and broadcast inputs, and Metal kernels launched over multi-dim grids, including those generated by `torch.compile` ([#201997](https://github.com/pytorch/pytorch/pull/201997), [#202036](https://github.com/pytorch/pytorch/pull/202036), [#202300](https://github.com/pytorch/pytorch/pull/202300), [#202373](https://github.com/pytorch/pytorch/pull/202373), [#202744](https://github.com/pytorch/pytorch/pull/202744), [#206654](https://github.com/pytorch/pytorch/pull/206654))
- Speed up MPS reductions over non-adjacent dims and `argmax`/`argmin`/`max(dim)`/`min(dim)` over short dims (up to 11x) ([#206975](https://github.com/pytorch/pytorch/pull/206975), [#206979](https://github.com/pytorch/pytorch/pull/206979))
- Speed up MPS `bincount` by up to several thousand times when most inputs fall in one bin, batched LU solves of small matrices (up to 3.7x), small `linalg.eigh` inputs by no longer falling back to the CPU, and `Tensor.resize_` by up to 6x on small storages ([#201045](https://github.com/pytorch/pytorch/pull/201045), [#206893](https://github.com/pytorch/pytorch/pull/206893), [#203272](https://github.com/pytorch/pytorch/pull/203272), [#199689](https://github.com/pytorch/pytorch/pull/199689))
- Commit the MPS command buffer every 16 encoded kernels so the GPU starts work sooner, improving compiled LLM decode throughput by up to 19% ([#200181](https://github.com/pytorch/pytorch/pull/200181))
- Use native fp8 matrix multiplication for `float8_e4m3fn` scaled matmul on MPS on macOS 27 ([#202545](https://github.com/pytorch/pytorch/pull/202545))
### docs
- Document `torch.mps.Stream`, `torch.mps.stream`, `torch.mps.current_stream`, `torch.mps.default_stream` and `torch.mps.set_stream` ([#203652](https://github.com/pytorch/pytorch/pull/203652))
### devs
### not user facing
- MPS test changes: remove tests duplicated by device-generic or OpInfo suites, run more device-generic suites on MPS, fix expected failures, tolerances, memory use and reference cycles ([#200576](https://github.com/pytorch/pytorch/pull/200576), [#200579](https://github.com/pytorch/pytorch/pull/200579), [#202026](https://github.com/pytorch/pytorch/pull/202026), [#202027](https://github.com/pytorch/pytorch/pull/202027), [#202894](https://github.com/pytorch/pytorch/pull/202894), [#201950](https://github.com/pytorch/pytorch/pull/201950), [#201836](https://github.com/pytorch/pytorch/pull/201836), [#201955](https://github.com/pytorch/pytorch/pull/201955), [#202803](https://github.com/pytorch/pytorch/pull/202803))
- Internal MPS refactors: rename `LayerNorm.metal` to `Normalization.metal`, split the linear algebra sources, remove dead SDPA code, share Metal matmul kernels between dense and grouped matmul, share one dense pooling kernel between `max_pool2d` and `avg_pool2d`, use `std::in_range` for range checks, and stop emitting an unused error buffer argument in Inductor-generated Metal kernels ([#201362](https://github.com/pytorch/pytorch/pull/201362), [#201557](https://github.com/pytorch/pytorch/pull/201557), [#201743](https://github.com/pytorch/pytorch/pull/201743), [#203060](https://github.com/pytorch/pytorch/pull/203060), [#203201](https://github.com/pytorch/pytorch/pull/203201), [#206619](https://github.com/pytorch/pytorch/pull/206619), [#203936](https://github.com/pytorch/pytorch/pull/203936), [#202232](https://github.com/pytorch/pytorch/pull/202232))
- Fix the include order in `StorageSharing.cpp` ([#201935](https://github.com/pytorch/pytorch/pull/201935))
- Migrate contained `C10_LIKELY`/`C10_UNLIKELY` uses to C++20 `[[likely]]`/`[[unlikely]]` ([#204081](https://github.com/pytorch/pytorch/pull/204081))
### security
