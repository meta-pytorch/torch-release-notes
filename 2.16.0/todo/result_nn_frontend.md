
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
- [safe_conv] CPU and CUDA pooling: migrate 190 conversions (#201921) ([#201921](https://github.com/pytorch/pytorch/pull/201921))
- [varlen] Propagate gradients through the returned lse ([#206399](https://github.com/pytorch/pytorch/pull/206399))
- Use torch.finfo(dtype).eps as F.normalize's default eps ([#204410](https://github.com/pytorch/pytorch/pull/204410))
### deprecation
### new features
### improvements
### bug fixes
- Fix CPU separable interpolation when the output width is 1 ([#204534](https://github.com/pytorch/pytorch/pull/204534))
### performance
- Faster NEON uint8 F.interpolate kernels for bilinear, bicubic, lanczos ([#205668](https://github.com/pytorch/pytorch/pull/205668))
### docs
- Document how adaptive max pooling computes its pooling regions ([#196346](https://github.com/pytorch/pytorch/pull/196346))
### devs
### Untopiced
- [docs] Document parameter types for LP pooling APIs ([#199695](https://github.com/pytorch/pytorch/pull/199695))
- Reject non-contiguous noise on CUDA instead of silently dropping its writes ([#196088](https://github.com/pytorch/pytorch/pull/196088))
- [native] Share RMSNorm forward and backward kernel launchers ([#197008](https://github.com/pytorch/pytorch/pull/197008))
- [native] Reduce RMSNorm JIT host overhead ([#197009](https://github.com/pytorch/pytorch/pull/197009))
- [native] Optimize RMSNorm backward reduction and dispatch ([#197011](https://github.com/pytorch/pytorch/pull/197011))
- Improve CPU Col2im speed and reduce output storage ([#198123](https://github.com/pytorch/pytorch/pull/198123))
- [ROCm] Clamp nearest2d backward launch grid ([#198196](https://github.com/pytorch/pytorch/pull/198196))
- Fix oversized storage for reduced MSE loss ([#199823](https://github.com/pytorch/pytorch/pull/199823))
- Size the output of rrelu_with_noise   ([#196087](https://github.com/pytorch/pytorch/pull/196087))
- Fix oversized storage for reduced Smooth L1 loss ([#200894](https://github.com/pytorch/pytorch/pull/200894))
- Fix huber loss backward for mixed inputs ([#192027](https://github.com/pytorch/pytorch/pull/192027))
- fix sdp pickling ([#200977](https://github.com/pytorch/pytorch/pull/200977))
- [SDPA] Fix mem-efficient attention backward segfault with CUDA dropout seed/offset outside graph capture ([#201128](https://github.com/pytorch/pytorch/pull/201128))
- Allow PrivateUse1 devices in flex attention ([#201098](https://github.com/pytorch/pytorch/pull/201098))
- Add documentation for SDPBackend ([#201175](https://github.com/pytorch/pytorch/pull/201175))
- [ATen] Size the layer_norm backward grad-input block to the row width (#201782) ([#201782](https://github.com/pytorch/pytorch/pull/201782))
- [CUDA] Keep layer_norm/rms_norm huge-M gamma/beta partial sums in fp32 ([#201867](https://github.com/pytorch/pytorch/pull/201867))
- [cuDNN] Fix CTC loss for strided log_probs and zero-initialize its gradient ([#203097](https://github.com/pytorch/pytorch/pull/203097))
- [CUDA] Add deterministic bilinear2d backward ([#197714](https://github.com/pytorch/pytorch/pull/197714))
- [ROCm] Launch one thread per output in the channels-first upsample_bilinear2d forward ([#202762](https://github.com/pytorch/pytorch/pull/202762))
- [AI Codemod][Trunk Test Fixer] Restore typing_extensions Self in torch.nn.Module to fix 51 type checks (#204058) ([#204058](https://github.com/pytorch/pytorch/pull/204058))
- [CUDA] Enable C10_LAUNCH_BOUNDS_2 on ctc_loss_log_alpha_gpu_kernel ([#195870](https://github.com/pytorch/pytorch/pull/195870))
- [CUDA] Make native CTC loss backward deterministic ([#201617](https://github.com/pytorch/pytorch/pull/201617))
- [cuDNN] Match Q and dQ layouts in varlen attention backward ([#205562](https://github.com/pytorch/pytorch/pull/205562))
- Fix LayerNorm returning non-zero on constant input ([#205793](https://github.com/pytorch/pytorch/pull/205793))
- [CUDA][ROCm] grid_sampler: keep 2D and 3D spatial offsets in the kernel's index type ([#204493](https://github.com/pytorch/pytorch/pull/204493))
- Preserve channels-last RGB decoder views in CPU uint8 inter-area resize ([#206464](https://github.com/pytorch/pytorch/pull/206464))
### not user facing
- Add ROCm-specific LSTM test for packed batch*seq above HIP max grid Y ([#195738](https://github.com/pytorch/pytorch/pull/195738))
- [typing] Accept a sequence of dims in the F.normalize stub ([#200212](https://github.com/pytorch/pytorch/pull/200212))
- [Test] Make common_nn.py device agnostic and enable xpu in TestNN add_test() ([#189653](https://github.com/pytorch/pytorch/pull/189653))
- [docs] Correct grouped_mm bias, out_dtype, and dtype documentation ([#191653](https://github.com/pytorch/pytorch/pull/191653))
- Build test_warp_softmax_64bit_indexing grad reference from device forward ([#200807](https://github.com/pytorch/pytorch/pull/200807))
- Factor log_softmax helpers out of the CPU and CUDA kernels ([#202240](https://github.com/pytorch/pytorch/pull/202240))
- Use fp32 tolerance for fp32 grads in test_batchnorm_nhwc_cpu ([#202210](https://github.com/pytorch/pytorch/pull/202210))
- Enable bicubic grid_sampler_3d for XPU ([#198623](https://github.com/pytorch/pytorch/pull/198623))
- [CI] Run test_nn with pytest-xdist inside its serial slot on CPU-only jobs ([#203349](https://github.com/pytorch/pytorch/pull/203349))
- [test] Run the oneDNN LSTM double-backward test once, with 2 layers ([#203586](https://github.com/pytorch/pytorch/pull/203586))
- [nn] Remove stale "remove forward" comments from ModuleList and ModuleDict ([#204996](https://github.com/pytorch/pytorch/pull/204996))
- Document weight in multilabel_soft_margin_loss and fix "Multilabel" typo ([#205720](https://github.com/pytorch/pytorch/pull/205720))
- [Test][XPU]Enabel XPU on TestNNDeviceType and skip known issues ([#198474](https://github.com/pytorch/pytorch/pull/198474))
- Fix `interpolate()` dispatching some channels-last image views to the slow path ([#205662](https://github.com/pytorch/pytorch/pull/205662))
- test_nn: Compare layer_norm huge-M gamma/beta backward against an fp64 CPU reference ([#206405](https://github.com/pytorch/pytorch/pull/206405))
- Cross-reference the logistic sigmoid APIs in the PyTorch docs ([#206287](https://github.com/pytorch/pytorch/pull/206287))
- Document single-element tuple support in avg_pool3d docs ([#206165](https://github.com/pytorch/pytorch/pull/206165))
- Handle undefined gradients in compiled autograd accumulation. ([#201427](https://github.com/pytorch/pytorch/pull/201427))
### security
