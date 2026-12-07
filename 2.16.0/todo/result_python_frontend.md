
# Release notes worksheet: python_frontend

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

## python_frontend
### bc breaking
- Make unset respect_saved_tensors_hooks a hard error when SAC saves under a user hook ([#200627](https://github.com/pytorch/pytorch/pull/200627))
- Print only metadata in Storage repr() and str(), never the data ([#204532](https://github.com/pytorch/pytorch/pull/204532))
### deprecation
### new features
### improvements
- Add tensor bounds support to stateless uniform API ([#199790](https://github.com/pytorch/pytorch/pull/199790))
- [FlopCounter] Support N-D and broadcast batch dims in SDPA formulas ([#206682](https://github.com/pytorch/pytorch/pull/206682))
### bug fixes
- Explain overload mismatches with each overload's own parse error ([#202248](https://github.com/pytorch/pytorch/pull/202248))
- [CUDA] Only take the split_with_sizes_copy.out fast path for dense, matching slices ([#203892](https://github.com/pytorch/pytorch/pull/203892))
- Fix torch.from_file(shared=True) zeroing byte 0 when growing a file ([#204910](https://github.com/pytorch/pytorch/pull/204910))
### performance
- Parallelize the CPU copy of transposed 2-D tensors ([#200770](https://github.com/pytorch/pytorch/pull/200770))
### docs
- Document stateless RNG guarantees on offset shift consistency + tests for randint ([#205522](https://github.com/pytorch/pytorch/pull/205522))
### devs
### Untopiced
- [MTIA] Remove the integer-remainder skip from the __rmod__ OpInfo ([#199923](https://github.com/pytorch/pytorch/pull/199923))
- Set gradcheck_nondet_tol for interpolate linear OpInfo ([#199901](https://github.com/pytorch/pytorch/pull/199901))
- Honor the interprocessing parameter in torch.Event ([#193090](https://github.com/pytorch/pytorch/pull/193090))
- Support torch.Event in torch.multiprocessing ([#193178](https://github.com/pytorch/pytorch/pull/193178))
- [Test] Gate FP8 row-wise sample on device support in sample_inputs_scaled_mm_v2 ([#194606](https://github.com/pytorch/pytorch/pull/194606))
- [XPU] Align XPU unit tests decorators and overrides. ([#186089](https://github.com/pytorch/pytorch/pull/186089))
- [XPU] Remove duplicate tolerance override for the same `test_backward_nn_functional_conv3d_xpu_float32` test case. ([#203031](https://github.com/pytorch/pytorch/pull/203031))
- Allow multinomial with >2**24 entries ([#204153](https://github.com/pytorch/pytorch/pull/204153))
- Compute multinomial internals in float for half and bfloat16 ([#204161](https://github.com/pytorch/pytorch/pull/204161))
- [special] Seed the monic Cephes denominators with 1 in bessel_j0/j1/y0/y1 and airy_ai ([#201324](https://github.com/pytorch/pytorch/pull/201324))
- Enable more test_ops on XPU ([#201841](https://github.com/pytorch/pytorch/pull/201841))
### not user facing
- [ROCm] Fix _scaled_mm_v2 OpInfo failures on gfx120x ([#199013](https://github.com/pytorch/pytorch/pull/199013))
- [BE][Test] Trim linear_cross_entropy OpInfo sample inputs ([#203278](https://github.com/pytorch/pytorch/pull/203278))
- [BE][Test] Trim mode OpInfo sample inputs ([#203277](https://github.com/pytorch/pytorch/pull/203277))
- Fix `sample_kwargs` in `polygamma` op info ([#174771](https://github.com/pytorch/pytorch/pull/174771))
- Update tolerances for tan* functions w/ complex dtypes on XPU ([#174667](https://github.com/pytorch/pytorch/pull/174667))
- [PyTorch] Skip the >2^24-category multinomial error input on MTIA (#205655) ([#205655](https://github.com/pytorch/pytorch/pull/205655))
### security
- Use  `c10::mul_overflows` in THPStorage_readFileRaw size computation ([#202236](https://github.com/pytorch/pytorch/pull/202236))
