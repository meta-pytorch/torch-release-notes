
# Release notes worksheet: quantization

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

## quantization
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
- [T273452478] Cache FBGEMM 8-bit embedding-bag kernel handles (#199610) ([#199610](https://github.com/pytorch/pytorch/pull/199610))
- [ao] HistogramObserver: score the full range before trimming in _non_linear_param_search ([#199981](https://github.com/pytorch/pytorch/pull/199981))
- [Autopilot][Test Fixer] Back out D123598050 to fix qnn_test/test_backward_compatibility numerics (#200604) ([#200604](https://github.com/pytorch/pytorch/pull/200604))
- Include headers for symbols previously reached through ATen/Context.h ([#200675](https://github.com/pytorch/pytorch/pull/200675))
- Raise a host-side error when casting to or from shell dtypes (float4_e2m1fn_x2, bits, int1-7/uint1-7) ([#201300](https://github.com/pytorch/pytorch/pull/201300))
- Add the torch.float8_e5m3fnu (NVIDIA UE5M3) shell dtype ([#201269](https://github.com/pytorch/pytorch/pull/201269))
- delete legacy TorchScript quantization workflows ([#201696](https://github.com/pytorch/pytorch/pull/201696))
- [ao] HistogramObserver: add opt-in consider_full_range to score the full range against the greedy search (#201172) ([#201172](https://github.com/pytorch/pytorch/pull/201172))
- [safe_conv] cuDNN MHA: migrate one conversion (#201933) ([#201933](https://github.com/pytorch/pytorch/pull/201933))
- [qnnpack] Add BTI landing pads to AArch64 assembly kernels ([#202805](https://github.com/pytorch/pytorch/pull/202805))
- [pytorch] Use safe_conv directly for strict integer callers (#202291) ([#202291](https://github.com/pytorch/pytorch/pull/202291))
- Avoid full-sized zero and one temporaries in losses, distributions, and quantization ([#203989](https://github.com/pytorch/pytorch/pull/203989))
- Fix torch.equal overread for quint2x4 packed storage ([#204046](https://github.com/pytorch/pytorch/pull/204046))
- [mkldnn][2/N] Use oneDNN types directly instead of ideep aliases ([#201053](https://github.com/pytorch/pytorch/pull/201053))
### not user facing
- [Testcase Refactoring] Fix docstring order in test_quantization.py ([#197778](https://github.com/pytorch/pytorch/pull/197778))
- [Testcase Refactoring] Add HardwareClassification GENERIC to test_adaround_eager.py ([#197804](https://github.com/pytorch/pytorch/pull/197804))
- AArch64: Enable clang build for PR's ([#198642](https://github.com/pytorch/pytorch/pull/198642))
- [Testcase Refactoring][quantization][fx] Add GENERIC hw_classification to test_model_report_fx.py ([#197872](https://github.com/pytorch/pytorch/pull/197872))
- [Testcase Refactoring] Add HardwareClassification GENERIC and migrate to PyTorch TestCase in test_quantized_tensor.py ([#198117](https://github.com/pytorch/pytorch/pull/198117))
- [Testcase Refactoring] Add HardwareClassification labels to test_quantized_functional.py ([#198139](https://github.com/pytorch/pytorch/pull/198139))
- [Testcase Refactoring] Add HardwareClassification labels to test_floatx.py ([#198170](https://github.com/pytorch/pytorch/pull/198170))
- [Testcase Refactoring] Add HardwareClassification labels and separate test_subclass to GENERIC class in test_bits.py ([#197861](https://github.com/pytorch/pytorch/pull/197861))
- [Testcase Refactoring] Add HardwareClassification labels to test_quantized_module.py ([#198310](https://github.com/pytorch/pytorch/pull/198310))
- [Testcase Refactoring] Add hw_classification to quantization core tes… ([#200236](https://github.com/pytorch/pytorch/pull/200236))
- [Testcase Refactoring][quantization][fx] Add GENERIC hw_classification to test_subgraph_rewriter.py ([#199471](https://github.com/pytorch/pytorch/pull/199471))
- [Testcase Refactoring] Classify numeric suite eager tests as generic ([#199645](https://github.com/pytorch/pytorch/pull/199645))
- [Testcase Refactoring] Classify eager QAT tests by hardware ([#200395](https://github.com/pytorch/pytorch/pull/200395))
- [Testcase Refactoring][quantization][eager] Add GENERIC hw_classification to test_fuse_eager.py ([#200312](https://github.com/pytorch/pytorch/pull/200312))
- [Testcase Refactoring][quantization][jit] Add GENERIC hw_classification to test_ondevice_quantization.py ([#200265](https://github.com/pytorch/pytorch/pull/200265))
- [Testcase Refactoring] [quantization] Annotate TestEqualizeFx with HardwareClassification.GENERIC ([#200575](https://github.com/pytorch/pytorch/pull/200575))
- [Testcase Refactoring][quantization] Add hw_classification labels to AO migration tests ([#197386](https://github.com/pytorch/pytorch/pull/197386))
- [c10d] Make Store::barrier respect getTimeout() for PrefixStore ([#201558](https://github.com/pytorch/pytorch/pull/201558))
- [Test] Classify FX quantization tests and enable the device tests on XPU ([#195576](https://github.com/pytorch/pytorch/pull/195576))
- [test][quantization] Enable the pt2e max_pool2d tests on XPU ([#195840](https://github.com/pytorch/pytorch/pull/195840))
- [mkldnn][10/N] Port forward FP Conv ops from ideep to ATen ([#205716](https://github.com/pytorch/pytorch/pull/205716))
- [Test][XPU] Enable XPU testing for test classes with allow_xpu=True ([#188963](https://github.com/pytorch/pytorch/pull/188963))
- [mkldnn][13/N] Port ideep quantized convolution into ATen ([#205973](https://github.com/pytorch/pytorch/pull/205973))
- [mkldnn][14/N] Port ideep transposed convolution into ATen ([#205974](https://github.com/pytorch/pytorch/pull/205974))
- [mkldnn][15/N] Port ideep quantized transposed convolution into ATen ([#205975](https://github.com/pytorch/pytorch/pull/205975))
- [mkldnn][16/N] Port ideep matmul (fp32 and quantized) into ATen ([#205976](https://github.com/pytorch/pytorch/pull/205976))
- [mkldnn][17/N] Port ideep's primitive cache and attr_t into ATen ([#205977](https://github.com/pytorch/pytorch/pull/205977))
- [mkldnn][19/N] Use MkldnnMemory as an alias for ideep::tensor (2/2) ([#205979](https://github.com/pytorch/pytorch/pull/205979))
- [mkldnn][20/N] Port ideep's utility helpers, constants and enums into ATen ([#205980](https://github.com/pytorch/pytorch/pull/205980))
- [mkldnn][23/N] Update comments that still describe ideep ([#206278](https://github.com/pytorch/pytorch/pull/206278))
- [mkldnn][25/N] Rename the itensor helpers for MkldnnMemory ([#206630](https://github.com/pytorch/pytorch/pull/206630))
### security
