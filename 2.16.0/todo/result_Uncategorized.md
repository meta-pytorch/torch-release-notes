
# Release notes worksheet: Uncategorized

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

## Uncategorized
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
### not user facing
- Add the Fake dispatch key to dispatch and guard code for the experimental C++ fake tensor ([#197175](https://github.com/pytorch/pytorch/pull/197175))
- Preserve pre-dispatch tracing in shallow copies of experimental C++ fake tensors ([#205518](https://github.com/pytorch/pytorch/pull/205518))
- Disambiguate `module: 64-bit` from `module: int overflow` in the issue triage bot's label descriptions ([#200654](https://github.com/pytorch/pytorch/pull/200654))
- Default the private `torch.nn.attention.experimental._paged_attention.PagedAttention` helper to the current accelerator instead of CUDA ([#196191](https://github.com/pytorch/pytorch/pull/196191))
  <!-- REVIEW: PagedAttention lives in a private module and has never appeared in release notes; promote it to nn_frontend bug fixes if you consider it public. -->
- Prune tests with known skip conditions before pytest sharding in CI ([#203625](https://github.com/pytorch/pytorch/pull/203625))
- Rework the `blockscaled_tma` MXFP quantization kernel behind `F.quantize_tensor`: return a 2-D swizzled scale, allow batch dims in any position, and use a CuTe layout for unswizzled scales ([#201660](https://github.com/pytorch/pytorch/pull/201660), [#201778](https://github.com/pytorch/pytorch/pull/201778), [#202064](https://github.com/pytorch/pytorch/pull/202064))
  <!-- REVIEW: these landed before F.quantize_tensor itself (#199022, new in 2.16, currently in the releng worksheet); check that its new-feature entry covers the n-d batch and arbitrary quantization-dim support from #201778. -->
- Update CODEOWNERS and OWNERSHIP.yaml for CI, CD, test infra, lint and the Triton pin ([#204958](https://github.com/pytorch/pytorch/pull/204958), [#204959](https://github.com/pytorch/pytorch/pull/204959), [#204960](https://github.com/pytorch/pytorch/pull/204960), [#204961](https://github.com/pytorch/pytorch/pull/204961), [#204962](https://github.com/pytorch/pytorch/pull/204962), [#205317](https://github.com/pytorch/pytorch/pull/205317), [#205186](https://github.com/pytorch/pytorch/pull/205186))
### security
