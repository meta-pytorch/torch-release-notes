
# Release notes worksheet: cudnn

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

## cudnn
### bc breaking
### deprecation
### new features
- Add `torch.nn.attention.enable_cudnn_sdp_python()` to serve cuDNN scaled dot product attention from NVIDIA's `nvidia-cudnn-frontend` Python package ([#195981](https://github.com/pytorch/pytorch/pull/195981), [#205573](https://github.com/pytorch/pytorch/pull/205573))

  The switch replaces the implementation of the cuDNN SDPA ops, including the cuDNN path of `varlen_attn`, with the one in `nvidia-cudnn-frontend` (version 1.32.3 or later). It selects an implementation only: `torch.backends.cuda.enable_cudnn_sdp()` still decides whether the cuDNN backend is eligible, and configurations the frontend does not support fall back to the built-in path. Nested tensor inputs, AOTInductor, and dense SDPA under `torch.compile` with `cpp_wrapper=True` keep the built-in implementation. `torch.nn.attention.cudnn_sdp_python_enabled()` reports whether the switch is on, and `torch.nn.attention.is_cudnn_sdp_python_available()` whether a usable frontend is installed.

  ```python
  # pip install "nvidia-cudnn-frontend>=1.32.3"
  import torch
  torch.nn.attention.enable_cudnn_sdp_python(True)
  ```
### improvements
- Size the cuDNN convolution workspace during benchmarking from only the configurations within the benchmark limit, instead of every candidate ([#203648](https://github.com/pytorch/pytorch/pull/203648))
### bug fixes
- Fix `torch.autocast("cuda", dtype=torch.bfloat16)` running cuDNN RNN, GRU and LSTM modules in float16; the cuDNN RNN autocast wrapper now casts to the autocast dtype ([#200697](https://github.com/pytorch/pytorch/pull/200697))
- Fall back from the cuDNN SDPA backend on SM 10.7 GPUs when the runtime cuDNN is older than 9.25, guarding against unsupported installations ([#201650](https://github.com/pytorch/pytorch/pull/201650))
- Raise clear errors such as `Expected input to have at least 3 dimensions` when `torch.cudnn_convolution` or `torch.cudnn_convolution_transpose` gets inputs with fewer than 3 dimensions, instead of illegal memory accesses ([#200625](https://github.com/pytorch/pytorch/issues/200625)) ([#201058](https://github.com/pytorch/pytorch/pull/201058))
  <!-- REVIEW: fixes #200625; checks added to the cuDNN convolution shape path -->
### performance
- Reduce cuDNN SDPA backward memory for nested and variable-length inputs (such as `varlen_attn`) by sizing its workspace by the total token count instead of batch size times the maximum sequence length ([#200847](https://github.com/pytorch/pytorch/pull/200847))
### docs
### devs
### not user facing
### security
