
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## cudnn
### bc breaking
### deprecation
### new features
- Add `torch.nn.attention.enable_cudnn_sdp_python()` to serve cuDNN SDPA from the `nvidia-cudnn-frontend` Python package (1.32.3+); unsupported cases use the built-in path ([#195981](https://github.com/pytorch/pytorch/pull/195981), [#205573](https://github.com/pytorch/pytorch/pull/205573))
### improvements
- Size the cuDNN convolution benchmark workspace only from configurations within the benchmark limit ([#203648](https://github.com/pytorch/pytorch/pull/203648))
### bug fixes
- Fix cuDNN RNNs running in float16 under bfloat16 `autocast`, and illegal memory accesses for `torch.cudnn_convolution` inputs under 3 dimensions ([#200697](https://github.com/pytorch/pytorch/pull/200697), [#201058](https://github.com/pytorch/pytorch/pull/201058))
- Fall back from cuDNN SDPA on SM 10.7 GPUs with cuDNN older than 9.25 ([#201650](https://github.com/pytorch/pytorch/pull/201650))
### performance
- Reduce cuDNN SDPA backward memory for nested and variable-length inputs such as `varlen_attn` ([#200847](https://github.com/pytorch/pytorch/pull/200847))
### docs
### devs
### not user facing
### security
