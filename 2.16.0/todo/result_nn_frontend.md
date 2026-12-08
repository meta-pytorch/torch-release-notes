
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## nn_frontend
### bc breaking
- `varlen_attn` now returns a differentiable lse with `return_aux=AuxRequest(lse=True)` ([#206399](https://github.com/pytorch/pytorch/pull/206399))

  Its gradient was silently dropped, giving wrong `q` and `k` gradients. On FA2 or cuDNN, backward now raises `NotImplementedError: Backpropagating through the lse returned by varlen_attn requires the FA4 ...`. Call `activate_flash_attention_impl("FA4")`, or detach an unused lse (required under `torch.compile` and reentrant checkpointing).

  Version 2.15:
  ```python
  (out.sum() + aux.lse.sum()).backward()  # lse gradient dropped
  ```

  Version 2.16:
  ```python
  (out.sum() + aux.lse.sum()).backward()  # correct on FA4, error otherwise
  lse = aux.lse.detach()  # unused lse
  ```
  <!-- REVIEW: needs CUDA; not run. -->
- `adaptive_avg_pool2d` raises `ValueError` instead of `RuntimeError` for invalid input or `output_size` ([#195550](https://github.com/pytorch/pytorch/pull/195550))

  `except RuntimeError:` no longer catches them.

  Version 2.15:
  ```python
  F.adaptive_avg_pool2d(x, (-1, 2))
  # RuntimeError: adaptive_avg_pool2d: elements of output_size must be greater than or equal to 0 ...
  ```

  Version 2.16:
  ```python
  F.adaptive_avg_pool2d(x, (-1, 2))
  # ValueError: (same message)
  ```
### deprecation
### new features
- Add `mode="inter-area"` to `F.interpolate` on CPU, matching OpenCV's `INTER_AREA` resize ([#205844](https://github.com/pytorch/pytorch/pull/205844))
### improvements
- Add deterministic CUDA backward for 2-D bilinear `F.interpolate` and `CTCLoss` ([#197714](https://github.com/pytorch/pytorch/pull/197714), [#201617](https://github.com/pytorch/pytorch/pull/201617))
- Allow `flex_attention` on PrivateUse1 devices and 5-D `bicubic` `F.grid_sample` on XPU ([#201098](https://github.com/pytorch/pytorch/pull/201098), [#198623](https://github.com/pytorch/pytorch/pull/198623))
- Raise a device-mismatch error for convolution input and weights on different devices ([#200035](https://github.com/pytorch/pytorch/pull/200035))
- Accept a sequence of dims in the `F.normalize` type stub ([#200212](https://github.com/pytorch/pytorch/pull/200212))
- Add an optional `grad_logsumexp` input to `aten::_flash_attention_backward`, so a loss that uses the logsumexp returned by flash attention gets its gradient with the FA4 backend; FA2, FA3, ROCm and XPU raise `NotImplementedError` when it is set ([#206398](https://github.com/pytorch/pytorch/pull/206398))
  <!-- REVIEW: SDPA flash-attention op change, not AOTInductor; the op is private, so it may belong in not user facing unless a public API exposes it -->
### bug fixes
- Fix CPU `F.interpolate` with output width 1, ROCm nearest 2-D backward and `grid_sample` on huge inputs ([#204534](https://github.com/pytorch/pytorch/pull/204534), [#198196](https://github.com/pytorch/pytorch/pull/198196), [#204493](https://github.com/pytorch/pytorch/pull/204493))
- Fix mixed-dtype `huber_loss` backward, zero `binary_cross_entropy_with_logits` gradients for large logits, cuDNN `CTCLoss` with strided `log_probs`, and oversized reduced `mse_loss`/`smooth_l1_loss` outputs ([#192027](https://github.com/pytorch/pytorch/pull/192027), [#202129](https://github.com/pytorch/pytorch/pull/202129), [#203097](https://github.com/pytorch/pytorch/pull/203097), [#199823](https://github.com/pytorch/pytorch/pull/199823), [#200894](https://github.com/pytorch/pytorch/pull/200894))
- Fix CUDA `layer_norm`/`rms_norm` half-precision weight gradients past 65,536 rows and nonzero `LayerNorm` output on constant rows ([#201867](https://github.com/pytorch/pytorch/pull/201867), [#205793](https://github.com/pytorch/pytorch/pull/205793))
- Fix SDPA misaligned-address errors, a mem-efficient backward segfault with CUDA graphs, cuDNN `varlen_attn` `q` gradients for fused QKV views, and pickling of `SDPBackend` ([#199304](https://github.com/pytorch/pytorch/pull/199304), [#201128](https://github.com/pytorch/pytorch/pull/201128), [#205562](https://github.com/pytorch/pytorch/pull/205562), [#200977](https://github.com/pytorch/pytorch/pull/200977))
- Fix memory errors in `rrelu_with_noise` and CUDA `adaptive_avg_pool3d`; allow zero-channel `adaptive_avg_pool3d` input ([#196087](https://github.com/pytorch/pytorch/pull/196087), [#196088](https://github.com/pytorch/pytorch/pull/196088), [#202738](https://github.com/pytorch/pytorch/pull/202738))
### performance
- Speed up CPU `uint8` `F.interpolate` on Arm and for channels-last views like `hwc.permute(2, 0, 1)[None]` (output now channels-last) ([#205668](https://github.com/pytorch/pytorch/pull/205668), [#205662](https://github.com/pytorch/pytorch/pull/205662), [#206464](https://github.com/pytorch/pytorch/pull/206464))
  <!-- REVIEW: moved from bc breaking; only strides change. -->
- Speed up CUDA and ROCm `layer_norm`/`rms_norm` backward and the CuTeDSL `rms_norm` kernels ([#201782](https://github.com/pytorch/pytorch/pull/201782), [#197008](https://github.com/pytorch/pytorch/pull/197008), [#197009](https://github.com/pytorch/pytorch/pull/197009), [#197011](https://github.com/pytorch/pytorch/pull/197011))
  <!-- REVIEW: when do CuTeDSL kernels run? -->
- Speed up CPU `F.fold`/`F.unfold` backward, ROCm `upsample_bilinear2d` and CUDA `max_pool2d` backward ([#198123](https://github.com/pytorch/pytorch/pull/198123), [#202762](https://github.com/pytorch/pytorch/pull/202762), [#200046](https://github.com/pytorch/pytorch/pull/200046))
### docs
- Document adaptive max pooling regions, `SDPBackend`, and parameter types of several pooling and loss functions ([#196346](https://github.com/pytorch/pytorch/pull/196346), [#201175](https://github.com/pytorch/pytorch/pull/201175), [#199695](https://github.com/pytorch/pytorch/pull/199695), [#205720](https://github.com/pytorch/pytorch/pull/205720), [#206165](https://github.com/pytorch/pytorch/pull/206165))
- Fix the `grouped_mm` docs and cross-reference the sigmoid APIs ([#191653](https://github.com/pytorch/pytorch/pull/191653), [#206287](https://github.com/pytorch/pytorch/pull/206287))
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
