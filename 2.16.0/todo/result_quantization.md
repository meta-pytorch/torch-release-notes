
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
- Remove the legacy TorchScript graph-mode quantization workflow ([#201696](https://github.com/pytorch/pytorch/pull/201696))

  TorchScript graph-mode quantization, which quantized a scripted or traced `ScriptModule`, was never officially released and has been superseded by FX graph-mode and PT2E quantization. These functions are removed from both `torch.ao.quantization` and `torch.quantization`: `script_qconfig`, `script_qconfig_dict`, `fuse_conv_bn_jit`, `prepare_jit`, `prepare_dynamic_jit`, `convert_jit`, `convert_dynamic_jit`, `quantize_jit` and `quantize_dynamic_jit`. The modules `torch.ao.quantization.quantize_jit` and `torch.quantization.quantize_jit` are gone, as are the private `torch._C._jit_pass_*` bindings behind them (`_jit_pass_insert_observers`, `_jit_pass_insert_quant_dequant`, `_jit_pass_quant_finalize`, `_jit_pass_quant_fusion` and related passes). Code that uses them fails with `ImportError: cannot import name 'quantize_jit' from 'torch.ao.quantization'` or `ModuleNotFoundError: No module named 'torch.ao.quantization.quantize_jit'`. Quantize the eager `nn.Module` instead, with PT2E quantization (`torchao.quantization.pt2e`) or FX graph-mode quantization (`torch.ao.quantization.quantize_fx`).

  Version 2.15:
  ```python
  >>> from torch.ao.quantization import quantize_jit, default_qconfig
  >>> scripted = torch.jit.script(model.eval())
  >>> quantized = quantize_jit(scripted, {"": default_qconfig}, calibrate, [example_input])
  ```

  Version 2.16:
  ```python
  >>> from torch.ao.quantization import quantize_jit
  ImportError: cannot import name 'quantize_jit' from 'torch.ao.quantization'
  >>> # Quantize the eager module instead, e.g. with FX graph mode:
  >>> from torch.ao.quantization import get_default_qconfig_mapping
  >>> from torch.ao.quantization.quantize_fx import prepare_fx, convert_fx
  >>> prepared = prepare_fx(model.eval(), get_default_qconfig_mapping("x86"), (example_input,))
  >>> calibrate(prepared, example_input)
  >>> quantized = convert_fx(prepared)
  ```
- Casting to or from a shell dtype (`torch.float4_e2m1fn_x2`, `torch.bits1x8` ... `torch.bits16`, and the sub-byte `torch.int1`-`torch.int7` and `torch.uint1`-`torch.uint7`) now raises `NotImplementedError` on every device, including meta tensors, `FakeTensor`, `torch.compile` and zero-element tensors ([#201300](https://github.com/pytorch/pytorch/pull/201300))

  These dtypes have no elementwise conversions. Previously a cast from one of them hit a device-side assert on CUDA that poisoned the CUDA context, raised a generic `"copy_kernel" not implemented` error on CPU, and silently succeeded on meta tensors, under `FakeTensor` and for zero-element tensors (so `torch.compile` failed later in Inductor with `KeyError: torch.float4_e2m1fn_x2`). The new error explains how to reinterpret the bytes instead: for `float4_e2m1fn_x2`, `.view(torch.uint8)` and unpack the nibbles, low 4 bits first; for the other shell dtypes, `.view()` as a same-size integer dtype. Casts to a shell dtype on CUDA now raise `NotImplementedError`, a subclass of the `RuntimeError` they raised before.

  Version 2.15:
  ```python
  >>> x = torch.empty(4, dtype=torch.float4_e2m1fn_x2, device="meta")
  >>> x.to(torch.bfloat16).dtype
  torch.bfloat16
  >>> torch.empty(0, dtype=torch.float4_e2m1fn_x2).to(torch.float32)
  tensor([])
  ```

  Version 2.16:
  ```python
  >>> x = torch.empty(4, dtype=torch.float4_e2m1fn_x2, device="meta")
  >>> x.to(torch.bfloat16)
  NotImplementedError: Casting from Float4_e2m1fn_x2 to BFloat16 is not supported. torch.float4_e2m1fn_x2 packs two fp4 values per byte, so there is no elementwise conversion. To decode, use .view(torch.uint8) and unpack the nibbles (low 4 bits are the first element, high 4 bits the second); ...
  >>> torch.zeros(2, dtype=torch.uint8).view(torch.bits8).to(torch.float32)
  NotImplementedError: Casting from Bits8 to Float is not supported: Bits8 is a shell dtype with no defined conversions. Use .view() to reinterpret the bytes as a same-size integer dtype instead.
  ```
  <!-- REVIEW: Mostly a bug fix (CUDA device assert becomes a host error); placed here because meta, FakeTensor and zero-element casts that used to succeed now raise. The CUDA and MPS behavior was not run (CPU-only RC); the PR says MPS previously raised TypeError, unverified. -->
### deprecation
### new features
- Add the `torch.float8_e5m3fnu` dtype (NVIDIA UE5M3, an unsigned 8-bit float with 5 exponent and 3 mantissa bits, used as a block scale format) as a shell dtype on CPU and CUDA. It supports casts to and from other dtypes (round to nearest even, ignoring the sign and saturating overflow to 114688), creation, filling, `view`, copying, indexing, `cat`, printing, serialization and `torch.finfo`, but no arithmetic or type promotion ([#201269](https://github.com/pytorch/pytorch/pull/201269))
- Add a keyword-only `consider_full_range` option to `HistogramObserver`. With `consider_full_range=True`, the observer returns the full observed range when its quantization error is lower than the range the greedy search picks, so sparse far tails are no longer always clipped. The default, `False`, keeps the previous numerics ([#201172](https://github.com/pytorch/pytorch/pull/201172))
- Add `torch.nn.functional.quantize_tensor` and `torch.nn.functional.quantize_tensor_dual` to quantize a tensor to MXFP8 (round-to-nearest-even) along one 2D axis, or along an axis and its inverse ([#199022](https://github.com/pytorch/pytorch/pull/199022))
### improvements
### bug fixes
- Fix `torch.equal` on `quint2x4` tensors reading past the end of their storage, which could return `False` for identical tensors ([#204046](https://github.com/pytorch/pytorch/pull/204046))
- Fix float32 to `torch.float8_e8m0fnu` rounding of float32 subnormals: magnitudes in (2^-127, 1.5·2^-127) now round to the nearer value 2^-127 instead of 2^-126 (the sign is ignored). C++ extensions get the fix when rebuilt, because the conversion is inline in a header-only API. The rounding rules are now documented in the `torch.dtype` attributes page. For example, `torch.tensor([1.2 * 2.0**-127]).to(torch.float8_e8m0fnu).float()` returns `5.877e-39` (2^-127) in 2.16 and returned `1.1755e-38` (2^-126) in 2.15 ([#204208](https://github.com/pytorch/pytorch/pull/204208))
  <!-- REVIEW: The author wrote a numerics BC note for this fix; decide whether it should be promoted to bc breaking (the before/after example above was run and matches). -->
### performance
- Speed up quantized 8-bit `embedding_bag` on CPU by caching FBGEMM kernel handles across calls (about 13% faster per call for small bags) ([#199610](https://github.com/pytorch/pytorch/pull/199610))
- Avoid allocating full-size zero and one temporaries in `cosine_embedding_loss`, `hinge_embedding_loss`, several `torch.distributions` and quantization observer utilities ([#203989](https://github.com/pytorch/pytorch/pull/203989))
- Use FBGEMM's thread-local N-bit kernel caches in the quantized CPU embedding bag ops, removing global lock contention ([#200898](https://github.com/pytorch/pytorch/pull/200898))
### docs
### devs
- Mark the QNNPACK AArch64 assembly kernels as BTI-compatible when building with branch target enforcement (`-mbranch-protection=bti` or `standard`), so libraries that link them keep BTI protection ([#202805](https://github.com/pytorch/pytorch/pull/202805))
### not user facing
- Annotate quantization tests with hardware classifications and enable the FX, PT2E and other device tests on XPU ([#197778](https://github.com/pytorch/pytorch/pull/197778), [#197804](https://github.com/pytorch/pytorch/pull/197804), [#197872](https://github.com/pytorch/pytorch/pull/197872), [#198117](https://github.com/pytorch/pytorch/pull/198117), [#198139](https://github.com/pytorch/pytorch/pull/198139), [#198170](https://github.com/pytorch/pytorch/pull/198170), [#197861](https://github.com/pytorch/pytorch/pull/197861), [#198310](https://github.com/pytorch/pytorch/pull/198310), [#200236](https://github.com/pytorch/pytorch/pull/200236), [#199471](https://github.com/pytorch/pytorch/pull/199471), [#199645](https://github.com/pytorch/pytorch/pull/199645), [#200395](https://github.com/pytorch/pytorch/pull/200395), [#200312](https://github.com/pytorch/pytorch/pull/200312), [#200265](https://github.com/pytorch/pytorch/pull/200265), [#200575](https://github.com/pytorch/pytorch/pull/200575), [#197386](https://github.com/pytorch/pytorch/pull/197386), [#195576](https://github.com/pytorch/pytorch/pull/195576), [#195840](https://github.com/pytorch/pytorch/pull/195840), [#188963](https://github.com/pytorch/pytorch/pull/188963))
- Port oneDNN (mkldnn) convolution, transposed convolution, matmul, primitive cache and utility code from ideep into ATen, and use oneDNN types directly instead of ideep aliases, with no behavior change ([#201053](https://github.com/pytorch/pytorch/pull/201053), [#205716](https://github.com/pytorch/pytorch/pull/205716), [#205973](https://github.com/pytorch/pytorch/pull/205973), [#205974](https://github.com/pytorch/pytorch/pull/205974), [#205975](https://github.com/pytorch/pytorch/pull/205975), [#205976](https://github.com/pytorch/pytorch/pull/205976), [#205977](https://github.com/pytorch/pytorch/pull/205977), [#205979](https://github.com/pytorch/pytorch/pull/205979), [#205980](https://github.com/pytorch/pytorch/pull/205980))
- Migrate integer conversions to `c10::safe_conv`, keeping the existing overflow error messages ([#202291](https://github.com/pytorch/pytorch/pull/202291), [#201933](https://github.com/pytorch/pytorch/pull/201933))
- Include headers for symbols previously reached through `ATen/Context.h` ([#200675](https://github.com/pytorch/pytorch/pull/200675))
- Enable Clang builds on AArch64 in CI, with a small source fix in quantized `embedding_bag` ([#198642](https://github.com/pytorch/pytorch/pull/198642))
- Add the CuTeDSL `blockscaled_tma` MXFP8 quantization kernel, reachable only through private wrappers in this PR ([#198947](https://github.com/pytorch/pytorch/pull/198947))
### security
