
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## build_frontend
### bc breaking
### deprecation
### new features
### improvements
- Stop reporting a spurious GCC 4.2 compiler in `torch.__config__.show()` for Clang builds ([#204479](https://github.com/pytorch/pytorch/pull/204479))
### bug fixes
- Stop preloading every DLL in `torch\lib` on `import torch` on Windows; a stray or broken DLL in that directory no longer makes the import fail. Libraries now load on demand, except the bundled cuDNN DLLs, which are still preloaded so wheels that bundle cuDNN work without cuDNN on `PATH`. The `PATH` fallback for Windows versions without `AddDllDirectory` (before Windows 8 without KB2533623) is removed ([#202206](https://github.com/pytorch/pytorch/pull/202206), [#203663](https://github.com/pytorch/pytorch/pull/203663))
- Fix parallel builds of several C++ extensions with `build_ext -j`, which could silently produce extensions with no compiled objects and corrupt ninja's dependency log, by serializing ninja per build directory ([#192251](https://github.com/pytorch/pytorch/pull/192251))
- Fix compiler crashes (internal compiler errors) when building from source with GCC 15.1 and 15.2 on AArch64 with SVE, and with GCC 16.1 ([#203547](https://github.com/pytorch/pytorch/pull/203547), [#204093](https://github.com/pytorch/pytorch/pull/204093))
- Fix building from source on systems that use the musl C library ([#203668](https://github.com/pytorch/pytorch/pull/203668))
- Fix the CMake error `set given invalid arguments: FORCE specified without CACHE` when configuring with `USE_ITT=ON` and ITT is not found ([#205118](https://github.com/pytorch/pytorch/pull/205118))
- Re-enable FBGEMM in Windows x64 builds, which had been silently disabled because CMake reports the processor as `AMD64`. Windows now supports the `x86` and `fbgemm` quantized engines again, and the default quantized engine is `x86`, matching Linux; torchvision's pretrained quantized models load again. Also fix MSVC AVX flag detection ([#198490](https://github.com/pytorch/pytorch/pull/198490))
  <!-- REVIEW: I could not verify this on Windows. Check that the 2.16 Windows wheels report ['onednn', 'x86', 'fbgemm'] in torch.backends.quantized.supported_engines. -->
### performance
### docs
### devs
- Build NCCL EP by default when building with CUDA and NCCL, which enables the NCCL EP based token-switch support; set `USE_NCCL_EP=OFF` to opt out ([#204363](https://github.com/pytorch/pytorch/pull/204363))
  <!-- REVIEW: check how to name TokenSwitchNCCL for OSS users, and whether it needs its own entry in a distributed worksheet. -->
- Support NNPACK builds without network access: set `PYTHON_SIX_SOURCE_DIR` to a local copy of the `six` package so that PeachPy does not download it ([#188263](https://github.com/pytorch/pytorch/pull/188263))
- Fix `import torch` failing with a misleading dlopen error, and `torch.utils.cmake_prefix_path` pointing at the source tree, in redirect-mode editable installs (scikit-build-core) whose checkout holds stale build artifacts; torch now finds its installed libraries through the import system instead of `__file__` and warns about the leftovers ([#195587](https://github.com/pytorch/pytorch/pull/195587))
- Add the `LLVM_BOLT_PROFILES_DIR` build option for BOLT-optimized builds: leave it unset to use the bundled profiles, point it at an empty directory to build BOLT-instrumentable binaries for collecting profiles, or point it at collected profiles to optimize with them ([#199607](https://github.com/pytorch/pytorch/pull/199607))
- Report how much of each BOLT profile is ignored or unmatched, with absolute counts, in the BOLT profile quality report that BOLT-enabled builds print ([#199854](https://github.com/pytorch/pytorch/pull/199854))
- Stop CMake configuration with `Python < 3.11 is no longer supported by PyTorch` when building from source with Python 3.10, matching the 3.11 minimum in `pyproject.toml`; this also catches builds that skip `requires-python`, such as `python setup.py develop` ([#202290](https://github.com/pytorch/pytorch/pull/202290))
  <!-- REVIEW: no release notes label; only cmake/Dependencies.cmake changes; companion of #202271, which raises the package-metadata minimum and is in the skip worksheet, so the owner may want to group them -->
- Remove the CMake mobile build path (`INTERN_BUILD_MOBILE`, `BUILD_MOBILE_AUTOGRAD` and the EigenBLAS fallback); configuring CMake with an Android or iOS toolchain now attempts a regular build instead of switching to mobile settings ([#205514](https://github.com/pytorch/pytorch/pull/205514))
### not user facing
### security
