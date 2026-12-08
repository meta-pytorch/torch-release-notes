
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## quantization
### bc breaking
- Remove TorchScript graph-mode quantization (`quantize_jit`, `prepare_jit`, `convert_jit`, their `_dynamic_` variants, `fuse_conv_bn_jit`, `script_qconfig`, `script_qconfig_dict`) from `torch.ao.quantization` and `torch.quantization` ([#201696](https://github.com/pytorch/pytorch/pull/201696))

  Imports now fail with `ImportError: cannot import name 'quantize_jit' from 'torch.ao.quantization'` or `No module named 'torch.ao.quantization.quantize_jit'`. Quantize the eager module with PT2E (`torchao.quantization.pt2e`) or FX graph mode.

  Version 2.15:
  ```python
  >>> q = quantize_jit(torch.jit.script(model), {"": default_qconfig}, calibrate, [x])
  ```

  Version 2.16:
  ```python
  >>> from torch.ao.quantization.quantize_fx import prepare_fx, convert_fx
  >>> prepared = prepare_fx(model, get_default_qconfig_mapping("x86"), (x,))
  >>> calibrate(prepared, x)
  >>> q = convert_fx(prepared)
  ```
- Casting to or from a shell dtype (`torch.float4_e2m1fn_x2`, `torch.bits*`, `torch.int1`-`int7`, `torch.uint1`-`uint7`) now raises `NotImplementedError` on every device ([#201300](https://github.com/pytorch/pytorch/pull/201300))

  Meta, `FakeTensor` and zero-element casts used to succeed, so `torch.compile` failed later; CUDA hit a device-side assert. Reinterpret the bytes with `.view()` instead.

  Version 2.15:
  ```python
  >>> torch.empty(0, dtype=torch.float4_e2m1fn_x2).float()
  tensor([])
  ```

  Version 2.16:
  ```python
  >>> torch.empty(0, dtype=torch.float4_e2m1fn_x2).float()
  NotImplementedError: Casting from Float4_e2m1fn_x2 to Float is not supported. ...
  ```
  <!-- REVIEW: CUDA/MPS behavior not run. -->
### deprecation
### new features
- Add the `torch.float8_e5m3fnu` dtype (NVIDIA UE5M3 block scales) on CPU and CUDA, without arithmetic ([#201269](https://github.com/pytorch/pytorch/pull/201269))
- Add `torch.nn.functional.quantize_tensor` and `quantize_tensor_dual` for MXFP8 quantization ([#199022](https://github.com/pytorch/pytorch/pull/199022))
- Add `HistogramObserver(consider_full_range=True)` to keep the full range when it has lower error ([#201172](https://github.com/pytorch/pytorch/pull/201172))
### improvements
### bug fixes
- Fix `torch.equal` overreading `quint2x4` storage ([#204046](https://github.com/pytorch/pytorch/pull/204046))
- Fix `torch.float8_e8m0fnu` casts rounding some float32 subnormals up to 2^-126 ([#204208](https://github.com/pytorch/pytorch/pull/204208))
  <!-- REVIEW: Numerics change; promote to bc breaking? -->
### performance
- Speed up CPU quantized `embedding_bag` by caching FBGEMM kernels ([#199610](https://github.com/pytorch/pytorch/pull/199610), [#200898](https://github.com/pytorch/pytorch/pull/200898))
- Avoid full-size temporaries in observers, embedding losses and `torch.distributions` ([#203989](https://github.com/pytorch/pytorch/pull/203989))
### docs
### devs
- Mark QNNPACK AArch64 assembly kernels BTI-compatible ([#202805](https://github.com/pytorch/pytorch/pull/202805))
### not user facing
- Annotate quantization tests with hardware classifications and enable the FX, PT2E and other device tests on XPU ([#197778](https://github.com/pytorch/pytorch/pull/197778), [#197804](https://github.com/pytorch/pytorch/pull/197804), [#197872](https://github.com/pytorch/pytorch/pull/197872), [#198117](https://github.com/pytorch/pytorch/pull/198117), [#198139](https://github.com/pytorch/pytorch/pull/198139), [#198170](https://github.com/pytorch/pytorch/pull/198170), [#197861](https://github.com/pytorch/pytorch/pull/197861), [#198310](https://github.com/pytorch/pytorch/pull/198310), [#200236](https://github.com/pytorch/pytorch/pull/200236), [#199471](https://github.com/pytorch/pytorch/pull/199471), [#199645](https://github.com/pytorch/pytorch/pull/199645), [#200395](https://github.com/pytorch/pytorch/pull/200395), [#200312](https://github.com/pytorch/pytorch/pull/200312), [#200265](https://github.com/pytorch/pytorch/pull/200265), [#200575](https://github.com/pytorch/pytorch/pull/200575), [#197386](https://github.com/pytorch/pytorch/pull/197386), [#195576](https://github.com/pytorch/pytorch/pull/195576), [#195840](https://github.com/pytorch/pytorch/pull/195840), [#188963](https://github.com/pytorch/pytorch/pull/188963))
- Port oneDNN (mkldnn) convolution, transposed convolution, matmul, primitive cache and utility code from ideep into ATen, and use oneDNN types directly instead of ideep aliases, with no behavior change ([#201053](https://github.com/pytorch/pytorch/pull/201053), [#205716](https://github.com/pytorch/pytorch/pull/205716), [#205973](https://github.com/pytorch/pytorch/pull/205973), [#205974](https://github.com/pytorch/pytorch/pull/205974), [#205975](https://github.com/pytorch/pytorch/pull/205975), [#205976](https://github.com/pytorch/pytorch/pull/205976), [#205977](https://github.com/pytorch/pytorch/pull/205977), [#205979](https://github.com/pytorch/pytorch/pull/205979), [#205980](https://github.com/pytorch/pytorch/pull/205980))
- Migrate integer conversions to `c10::safe_conv`, keeping the existing overflow error messages ([#202291](https://github.com/pytorch/pytorch/pull/202291), [#201933](https://github.com/pytorch/pytorch/pull/201933))
- Include headers for symbols previously reached through `ATen/Context.h` ([#200675](https://github.com/pytorch/pytorch/pull/200675))
- Enable Clang builds on AArch64 in CI, with a small source fix in quantized `embedding_bag` ([#198642](https://github.com/pytorch/pytorch/pull/198642))
- Add the CuTeDSL `blockscaled_tma` MXFP8 quantization kernel, reachable only through private wrappers in this PR ([#198947](https://github.com/pytorch/pytorch/pull/198947))
- `HistogramObserver` range search change, backed out by #200604 before the cut; no net change ([#199981](https://github.com/pytorch/pytorch/pull/199981), [#200604](https://github.com/pytorch/pytorch/pull/200604))
### security
