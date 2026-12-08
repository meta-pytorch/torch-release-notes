
# Release notes worksheet: build_frontend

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

## build_frontend
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Fix `import torch` on Windows failing on a stray or broken DLL in `torch\lib` ([#202206](https://github.com/pytorch/pytorch/pull/202206), [#203663](https://github.com/pytorch/pytorch/pull/203663))
- Re-enable FBGEMM in Windows x64 builds, restoring the `x86` and `fbgemm` quantized engines ([#198490](https://github.com/pytorch/pytorch/pull/198490))
  <!-- REVIEW: unverified on Windows; check `supported_engines` in the 2.16 wheels. -->
- Fix `build_ext -j` producing empty C++ extensions ([#192251](https://github.com/pytorch/pytorch/pull/192251))
- Fix source builds with GCC 15.1/15.2 on AArch64 SVE, GCC 16.1, musl libc, and `USE_ITT=ON` without ITT ([#203547](https://github.com/pytorch/pytorch/pull/203547), [#204093](https://github.com/pytorch/pytorch/pull/204093), [#203668](https://github.com/pytorch/pytorch/pull/203668), [#205118](https://github.com/pytorch/pytorch/pull/205118))
- Fix `torch.__config__.show()` reporting GCC 4.2 for Clang builds ([#204479](https://github.com/pytorch/pytorch/pull/204479))
### performance
### docs
### devs
- Build NCCL EP by default with CUDA and NCCL; set `USE_NCCL_EP=OFF` to opt out ([#204363](https://github.com/pytorch/pytorch/pull/204363))
  <!-- REVIEW: does the NCCL EP feature need a distributed entry? -->
- Fail CMake configuration on Python 3.10 with `Python < 3.11 is no longer supported by PyTorch` ([#202290](https://github.com/pytorch/pytorch/pull/202290))
  <!-- REVIEW: group with #202271 (skip worksheet)? -->
- Fix `import torch` in editable installs whose checkout holds stale build artifacts ([#195587](https://github.com/pytorch/pytorch/pull/195587))
- Add the `LLVM_BOLT_PROFILES_DIR` option and profile match reporting for BOLT builds ([#199607](https://github.com/pytorch/pytorch/pull/199607), [#199854](https://github.com/pytorch/pytorch/pull/199854))
- Support offline NNPACK builds via `PYTHON_SIX_SOURCE_DIR` ([#188263](https://github.com/pytorch/pytorch/pull/188263))
- Remove the CMake mobile build path (`INTERN_BUILD_MOBILE`) ([#205514](https://github.com/pytorch/pytorch/pull/205514))
### not user facing
### security
