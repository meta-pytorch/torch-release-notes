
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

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
- [CPP FakeTensor] add Fake dispatch key to various places  ([#197175](https://github.com/pytorch/pytorch/pull/197175))
- [xpu] Fix incorrect device handle for pyzes on windows ([#198337](https://github.com/pytorch/pytorch/pull/198337))
- [xpu] Add device uuid via pyzes ([#198369](https://github.com/pytorch/pytorch/pull/198369))
- [triage-bot] Disambiguate `module: 64-bit` from `module: int overflow` ([#200654](https://github.com/pytorch/pytorch/pull/200654))
- Fix PagedAttention defaulting to CUDA on non-CUDA accelerators ([#196191](https://github.com/pytorch/pytorch/pull/196191))
- [docs] Move torch.utils submodule pages under utils/ and nest them in the sidebar ([#201404](https://github.com/pytorch/pytorch/pull/201404))
- Raise the CMake minimum Python to 3.11 ([#202290](https://github.com/pytorch/pytorch/pull/202290))
- [xpu][1/2] Support IPC support for expandable segment ([#201169](https://github.com/pytorch/pytorch/pull/201169))
- Prune existing skips before sharding ([#203625](https://github.com/pytorch/pytorch/pull/203625))
- [AArch64] Fix BF16 reciprocal and BF16/Half rsqrt rounding errors ([#203940](https://github.com/pytorch/pytorch/pull/203940))
- make `to_mxfp` reference function and `blockscaled_tma` kernel return a 2d swizzle ([#201660](https://github.com/pytorch/pytorch/pull/201660))
- blockscaled_tma: allow batch_dims in any position ([#201778](https://github.com/pytorch/pytorch/pull/201778))
- blockscaled_tma: make unswizzled scales use cute layout ([#202064](https://github.com/pytorch/pytorch/pull/202064))
- [CODEOWNERS] Route .ci/ to individual Dev Infra owners ([#204958](https://github.com/pytorch/pytorch/pull/204958))
- [CODEOWNERS] Give release binaries (CD) their own owner group ([#204959](https://github.com/pytorch/pytorch/pull/204959))
- [CODEOWNERS] Route .github/ to individual Dev Infra owners ([#204960](https://github.com/pytorch/pytorch/pull/204960))
- [CODEOWNERS] Route test infra to individual Dev Infra owners ([#204961](https://github.com/pytorch/pytorch/pull/204961))
- [CODEOWNERS] Route lint infra to huydhn and atalman ([#204962](https://github.com/pytorch/pytorch/pull/204962))
- [CODEOWNERS] Remove jathu and georgehong from /.ci/pytorch/ ([#205317](https://github.com/pytorch/pytorch/pull/205317))
- Exclude graph inputs from must_recompute in activation checkpointing ([#199629](https://github.com/pytorch/pytorch/pull/199629))
- [CPP FakeTensor] Preserve pre-dispatch tracing in shallow copies ([#205518](https://github.com/pytorch/pytorch/pull/205518))
- [BE] Remove INTERN_BUILD_MOBILE and the CMake mobile build path ([#205514](https://github.com/pytorch/pytorch/pull/205514))
- [CODEOWNERS] Add atalman, njriasan and warrendeng to the Triton pin owners ([#205186](https://github.com/pytorch/pytorch/pull/205186))
- Add normal docs to clamp_min and clamp_max ([#206846](https://github.com/pytorch/pytorch/pull/206846))
### not user facing
### security
