
# Release notes worksheet: nn_frontend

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

## nn_frontend
### bc breaking
- `F.interpolate` on CPU now returns a channels-last output for single-image `uint8` views that are channels-last except for the batch stride, such as `hwc.permute(2, 0, 1)[None]` ([#205662](https://github.com/pytorch/pytorch/pull/205662))

  This affects `bilinear`, `bicubic` and `lanczos` modes, with and without `antialias`, on CPU `uint8` inputs of shape `(1, C, H, W)`. These views used to be detected as contiguous, so they took the slow path and produced a contiguous (NCHW) output. They now take the fast AVX2/NEON path, which is several times faster, and the output is channels-last. Output values and shapes are unchanged; float inputs and other devices are unaffected. Code that calls `.view()` on the output or otherwise relies on its strides should call `.contiguous()` on it.

  Version 2.15:
  ```python
  >>> hwc = torch.randint(0, 256, (64, 48, 3), dtype=torch.uint8)
  >>> y = F.interpolate(hwc.permute(2, 0, 1)[None], size=(32, 24), mode="bilinear", antialias=True)
  >>> y.stride(), y.is_contiguous()
  ((2304, 768, 24, 1), True)
  ```

  Version 2.16:
  ```python
  >>> y = F.interpolate(hwc.permute(2, 0, 1)[None], size=(32, 24), mode="bilinear", antialias=True)
  >>> y.stride(), y.is_contiguous(memory_format=torch.channels_last)
  ((2304, 1, 72, 3), True)
  >>> y.contiguous().stride()  # restores the 2.15 layout
  (2304, 768, 24, 1)
  ```
  <!-- REVIEW: the PR author calls this a layout-only change; confirm it belongs in bc breaking rather than performance. -->
- The log-sum-exp returned by `torch.nn.attention.varlen.varlen_attn(..., return_aux=AuxRequest(lse=True))` is now differentiable ([#206399](https://github.com/pytorch/pytorch/pull/206399))

  Previously the returned lse never required grad, and its gradient was silently ignored, so losses that used the lse got wrong gradients for `q` and `k`. The lse now requires grad when the inputs do. Only the FA4 flash attention implementation can backpropagate through it. On the FA2 or cuDNN backends, a gradient that reaches the lse raises `NotImplementedError: Backpropagating through the lse returned by varlen_attn requires the FA4 flash attention implementation ...` (FA2) or `... is not supported by the cuDNN backend, which was selected ...` (cuDNN). To fix it, call `torch.nn.attention.activate_flash_attention_impl("FA4")` and enable `SDPBackend.FLASH_ATTENTION`, or use `flex_attention`. When FA4 is active and the lse is returned with grad enabled, Flash is now preferred over cuDNN by default; an explicit `sdpa_kernel(..., set_priority=True)` order still wins. Code that keeps the lse only for logging or inspection should call `lse.detach()`. This is required when a zero gradient reaches the lse even though the loss does not use it: when the lse is returned from a `torch.compile` region, or under reentrant activation checkpointing.

  Version 2.15:
  ```python
  out, aux = varlen_attn(q, k, v, cu_seq_q, cu_seq_k, max_q, max_k, return_aux=AuxRequest(lse=True))
  (out.sum() + aux.lse.sum()).backward()  # lse gradient silently dropped; q.grad and k.grad are wrong
  ```

  Version 2.16:
  ```python
  out, aux = varlen_attn(q, k, v, cu_seq_q, cu_seq_k, max_q, max_k, return_aux=AuxRequest(lse=True))
  (out.sum() + aux.lse.sum()).backward()  # correct with FA4; NotImplementedError on FA2 or cuDNN

  # If the lse does not feed the loss:
  lse = aux.lse.detach()
  ```
  <!-- REVIEW: needs a CUDA GPU with FA2/cuDNN/FA4; the example was not run, and the error text was taken from the merged diff. -->
- `adaptive_avg_pool2d` input validation errors now raise `ValueError` instead of `RuntimeError`, in eager, meta and decomposition paths alike, e.g. `ValueError: adaptive_avg_pool2d: elements of output_size must be greater than or equal to 0 but received {-1, 2}`; code that catches `RuntimeError` should catch `ValueError` ([#195550](https://github.com/pytorch/pytorch/pull/195550))
  <!-- REVIEW: label `release notes: nn`; verified RuntimeError on 2.15.0 and ValueError on the 2.16 RC for empty input and negative output_size; REVIEW: owner decides bc breaking vs improvements, 2.15 put similar NotImplementedError changes in bug fixes -->
### deprecation
### new features
- Add an `"inter-area"` mode to `F.interpolate` on CPU that matches OpenCV's `INTER_AREA` resize, about 4x faster than OpenCV for uint8 downscaling with AVX2/NEON ([#205844](https://github.com/pytorch/pytorch/pull/205844))
### improvements
- Add a deterministic CUDA backward for non-antialiased 2-D bilinear `F.interpolate`. With `torch.use_deterministic_algorithms(True)` it runs at about the speed of the default kernel, instead of a much slower decomposition ([#197714](https://github.com/pytorch/pytorch/pull/197714))
- Support CUDA `CTCLoss` backward under `torch.use_deterministic_algorithms(True)`, which used to raise. With `warn_only=True`, it now runs the slower deterministic kernel instead of warning ([#201617](https://github.com/pytorch/pytorch/pull/201617))
- Allow `flex_attention` on PrivateUse1 devices; compiling it requires the backend to register Inductor Triton codegen ([#201098](https://github.com/pytorch/pytorch/pull/201098))
- Support `bicubic` mode for 5-D input in `F.grid_sample` on XPU ([#198623](https://github.com/pytorch/pytorch/pull/198623))
- Accept a sequence of dims for `dim` in the `F.normalize` type stub ([#200212](https://github.com/pytorch/pytorch/pull/200212))
- Raise `Expected all tensors to be on the same device` when convolution input and weight or bias are on different devices, instead of a `NotImplementedError` about a missing kernel ([#200035](https://github.com/pytorch/pytorch/pull/200035))
### bug fixes
- Fix CPU `F.interpolate` returning the first output row for every row when the output width is 1 (`bilinear`, `bicubic` and `lanczos` with `antialias=True`, and `uint8` without it), and an internal assert or out-of-bounds write when the AVX2 `uint8` kernel resizes a 3-channel image to a single pixel ([#204534](https://github.com/pytorch/pytorch/pull/204534))
- Fix `huber_loss` backward raising `RuntimeError: Found dtype Double but expected Float` (or similar) when `input` and `target` have different dtypes ([#192027](https://github.com/pytorch/pytorch/pull/192027))
- Fix heap corruption in `rrelu_with_noise` on CPU with an `out=` tensor smaller than the input or an expanded `noise`, and silently dropped `noise` writes on CUDA with a non-contiguous `noise`. Both kinds of `noise` now raise an error ([#196087](https://github.com/pytorch/pytorch/pull/196087), [#196088](https://github.com/pytorch/pytorch/pull/196088))
- Fix `mse_loss` and `smooth_l1_loss` with `reduction="mean"` or `"sum"` returning a scalar that holds the full elementwise loss buffer in its storage ([#199823](https://github.com/pytorch/pytorch/pull/199823), [#200894](https://github.com/pytorch/pytorch/pull/200894))
- Fix pickling of `torch.nn.attention.SDPBackend` ([#200977](https://github.com/pytorch/pytorch/pull/200977))
- Fix a segfault in memory-efficient `scaled_dot_product_attention` backward with dropout when the forward ran in a CUDA graph and the backward did not, as with `torch.compile(mode="reduce-overhead")` ([#201128](https://github.com/pytorch/pytorch/pull/201128))
- Fix `nan` or zero weight and bias gradients from CUDA `layer_norm` and `rms_norm` with `float16`/`bfloat16` inputs of more than 65,536 rows ([#201867](https://github.com/pytorch/pytorch/pull/201867))
- Fix `LayerNorm` on CUDA and ROCm returning small non-zero values instead of 0 for constant input rows ([#205793](https://github.com/pytorch/pytorch/pull/205793))
- Fix cuDNN `CTCLoss` returning wrong, run-to-run varying losses for non-contiguous `log_probs` and leaving parts of the gradient uninitialized ([#203097](https://github.com/pytorch/pytorch/pull/203097))
- Fix wrong `q` gradients from cuDNN `varlen_attn` backward when `q` is a view into a fused QKV tensor ([#205562](https://github.com/pytorch/pytorch/pull/205562))
- Fix memory access faults and wrong results in `grid_sample` backward (and bicubic forward) on very large inputs that need 64-bit indexing on CUDA and ROCm ([#204493](https://github.com/pytorch/pytorch/pull/204493))
- Fix `hipErrorInvalidConfiguration` in nearest `F.interpolate` 2-D backward on large inputs on ROCm ([#198196](https://github.com/pytorch/pytorch/pull/198196))
- Fix misaligned-address errors in `scaled_dot_product_attention` on CUDA when q/k/v rows are not 16-byte aligned, by skipping the flash and cuDNN backends for such inputs ([#199304](https://github.com/pytorch/pytorch/pull/199304))
- Fix `binary_cross_entropy_with_logits` returning a zero gradient for large positive logits (for example `37.43` with target `1`) ([#202129](https://github.com/pytorch/pytorch/pull/202129))
  <!-- REVIEW: release notes: nn; fixes #195677; checked on 2.15.0 (0.0) and the 2.16.0 RC (-5.55e-17) -->
- Allow `adaptive_avg_pool3d` on inputs with zero channels (it returns an empty output, as `adaptive_avg_pool2d` already did), fix the CUDA 3D forward reading out of bounds for a 1-element `output_size`, and check input rank and dtypes the same way on CPU, CUDA and MPS ([#202738](https://github.com/pytorch/pytorch/pull/202738))
  <!-- REVIEW: zero-channel behavior checked on CPU with 2.15 and 2.16 -->
### performance
- Speed up CPU `uint8` `F.interpolate` with `bilinear`, `bicubic` and `lanczos` about 1.5-2.7x on Arm CPUs with dot-product instructions, such as Neoverse-V1 and V2 ([#205668](https://github.com/pytorch/pytorch/pull/205668))
- Speed up CPU `uint8` `inter-area` `F.interpolate` for single-image channels-last views such as `hwc.permute(2, 0, 1)[None]` by sending them to the fast kernel (2x on AVX2, 6.8x on Neoverse-V2) ([#206464](https://github.com/pytorch/pytorch/pull/206464))
- Speed up CPU `F.fold` and `F.unfold` backward by 2-19x, and allocate `F.fold` output at its own size instead of the input size ([#198123](https://github.com/pytorch/pytorch/pull/198123))
- Speed up the CuTeDSL `rms_norm` kernels on CUDA: lower host overhead and up to about 2x faster backward ([#197008](https://github.com/pytorch/pytorch/pull/197008), [#197009](https://github.com/pytorch/pytorch/pull/197009), [#197011](https://github.com/pytorch/pytorch/pull/197011))
  <!-- REVIEW: confirm when these CuTeDSL rms_norm overrides run (they register automatically if the CuTe DSL is installed) and whether this needs a qualifier for users. -->
- Speed up `layer_norm` and `rms_norm` backward on CUDA and ROCm for rows of 384 or fewer elements (up to 1.95x on NVIDIA and 2.3x on MI350) ([#201782](https://github.com/pytorch/pytorch/pull/201782))
- Speed up channels-first `upsample_bilinear2d` forward on ROCm when the output plane is small and there are many planes ([#202762](https://github.com/pytorch/pytorch/pull/202762))
- Speed up CUDA `max_pool2d` backward by removing the separate zero-fill of the input gradient; small benchmarks on H100 show 16-28% lower latency ([#200046](https://github.com/pytorch/pytorch/pull/200046))
### docs
- Document how adaptive max pooling computes its pooling regions ([#196346](https://github.com/pytorch/pytorch/pull/196346))
- Document `torch.nn.attention.SDPBackend` and its members ([#201175](https://github.com/pytorch/pytorch/pull/201175))
- Document parameter types for `lp_pool1d/2d/3d` and `LPPool1d/2d/3d`, `weight` in `multilabel_soft_margin_loss`, and single-element tuples in `avg_pool3d` ([#199695](https://github.com/pytorch/pytorch/pull/199695), [#205720](https://github.com/pytorch/pytorch/pull/205720), [#206165](https://github.com/pytorch/pytorch/pull/206165))
- Correct the `grouped_mm` documentation of `bias`, `out_dtype` and supported dtypes ([#191653](https://github.com/pytorch/pytorch/pull/191653))
- Cross-reference the logistic sigmoid APIs in the docs ([#206287](https://github.com/pytorch/pytorch/pull/206287))
### devs
### not user facing
- Use the `F.normalize` dtype-aware default `eps` (`torch.finfo(dtype).eps`) ([#204410](https://github.com/pytorch/pytorch/pull/204410))
  <!-- REVIEW: reverted on release/2.16 by #207626 (and on main), so it does not ship in 2.16; the 2.16 RC still defaults to eps=1e-12. Kept here only for traceability. -->
- Migrate pooling overflow checks to `c10::safe_conv`; #202291 restored the old `RuntimeError: value cannot be converted to type int without overflow` message before the branch cut, so 2.16 behaves like 2.15 (verified with the RC) ([#201921](https://github.com/pytorch/pytorch/pull/201921))
- Refactor `log_softmax` kernel helpers ([#202240](https://github.com/pytorch/pytorch/pull/202240))
- Fix a `typing.Self` import in `torch.nn.Module` added and fixed during this release cycle ([#204058](https://github.com/pytorch/pytorch/pull/204058))
- Remove stale comments from `ModuleList` and `ModuleDict` ([#204996](https://github.com/pytorch/pytorch/pull/204996))
- Make `test_nn` device-agnostic and enable it on XPU ([#189653](https://github.com/pytorch/pytorch/pull/189653), [#198474](https://github.com/pytorch/pytorch/pull/198474))
- Test fixes and test-runner changes ([#195738](https://github.com/pytorch/pytorch/pull/195738), [#200807](https://github.com/pytorch/pytorch/pull/200807), [#202210](https://github.com/pytorch/pytorch/pull/202210), [#203349](https://github.com/pytorch/pytorch/pull/203349), [#203586](https://github.com/pytorch/pytorch/pull/203586), [#206405](https://github.com/pytorch/pytorch/pull/206405))
### security
