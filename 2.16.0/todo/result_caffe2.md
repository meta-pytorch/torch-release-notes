
# Release notes worksheet: caffe2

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

## caffe2
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
- [caffe2] Use thread-local cache for N-bit embedding bags ([#200898](https://github.com/pytorch/pytorch/pull/200898))
- Remove unreachable `break`s in caffe2 flagged by `-Wunreachable-code-break` ([#202094](https://github.com/pytorch/pytorch/pull/202094))
- [caffe2] Preserve NNC FMA fusion with LLVM 24 (#201871) ([#201871](https://github.com/pytorch/pytorch/pull/201871))
- [targets2buck][caffe2] Move the dirsynced torch/fb and torch/fb/observers TARGETS files to BUCK (#203822) ([#203822](https://github.com/pytorch/pytorch/pull/203822))
### not user facing
- [caffe2] Drop dead arm64 standalone-par workaround for codegen binaries ([#200647](https://github.com/pytorch/pytorch/pull/200647))
- [caffe2][ovrsource] Link the AOTI aten C-shim into libtorch_ovrsource ([#201878](https://github.com/pytorch/pytorch/pull/201878))
- Fix `-Wunreachable-code-break` findings in `fbcode/caffe2`, `xplat/caffe2` ([#202093](https://github.com/pytorch/pytorch/pull/202093))
- [caffe2] Extract GraphExecGroupState to optimize Autograd TLS state (#201876) ([#201876](https://github.com/pytorch/pytorch/pull/201876))
- [targets2buck][caffe2] Move the dirsynced binaries, modules, torch/lib/libshm and torch/headeronly/macros TARGETS files to BUCK (#203262) ([#203262](https://github.com/pytorch/pytorch/pull/203262))
- Include <cstdint> in caffe2/utils/string_utils.h for int32_t ([#203668](https://github.com/pytorch/pytorch/pull/203668))
- [targets2buck][caffe2] Move the dirsynced caffe2/serialize, caffe2/perfkernels, tools/jit, rpc/metrics and elastic/rendezvous TARGETS files to BUCK (#204069) ([#204069](https://github.com/pytorch/pytorch/pull/204069))
- [targets2buck][caffe2] Move the dirsynced caffe2/caffe2 TARGETS file to BUCK (#204071) ([#204071](https://github.com/pytorch/pytorch/pull/204071))
- [targets2buck][caffe2] Move the dirsynced tools/autograd TARGETS file to BUCK (#204072) ([#204072](https://github.com/pytorch/pytorch/pull/204072))
- Quote help string in caffe2_update_option ([#205118](https://github.com/pytorch/pytorch/pull/205118))
### security
