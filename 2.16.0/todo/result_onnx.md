
# Release notes worksheet: onnx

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

## onnx
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Fix `torch.onnx.export(..., dynamo=True)` producing invalid ONNX models for int32 quantization: int32 `quantize_per_tensor`/`quantize_per_channel` now export as basic ops instead of a `QuantizeLinear` that outputs int32, and narrowed `quant_min`/`quant_max` ranges on other dtypes are now clipped instead of ignored ([#200180](https://github.com/pytorch/pytorch/pull/200180))
- Fix `torch.onnx.export(..., dynamo=True, verbose=True)` raising `UnicodeEncodeError` on terminals without UTF-8 encoding (such as `cp1252`); progress messages now use `[OK]` and `[FAIL]` markers ([#199522](https://github.com/pytorch/pytorch/pull/199522))
- Fix boolean `add` exporting as an invalid ONNX graph; it now exports as `Or` ([#203941](https://github.com/pytorch/pytorch/pull/203941))
### performance
### docs
### devs
### Untopiced
### not user facing
- Add hardware classification to the ONNX torchlib op tests ([#195125](https://github.com/pytorch/pytorch/pull/195125))
### security
