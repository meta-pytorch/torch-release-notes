# cherry picks

Commits that reached release/2.16 after the branch cut through cherry-picks (21 commits on release/2.16 as of 2026-12-11).
User-facing entries live in their area worksheets so merge.py includes them; this file records where each went.

## added to worksheets

- #207152: `todo/result_dynamo.md`, bug fixes
- #205172: `todo/result_export.md`, bug fixes
- #207399: `todo/result_cpu (x86).md`, bug fixes
- #207266: `done/result_xpu.md`, bug fixes
- #204437: `todo/result_python_frontend.md`, bc breaking
- #208215: `done/result_distributed (c10d).md`, bug fixes
- #205255: `done/result_cpp_frontend.md`, bc breaking
- #205828: `done/result_cpp_frontend.md`, improvements

## not user facing

### Release Engineering
- Release-only changes applied to the release/2.16 branch ([#207156](https://github.com/pytorch/pytorch/pull/207156))
- Install torchvision from the cu134 index in test-channel Docker images for CUDA 13.5 and newer ([#207308](https://github.com/pytorch/pytorch/pull/207308))
- Declare the same CUDA dependency list in Linux and Windows CUDA wheel metadata; each platform installs the same packages as before ([#207787](https://github.com/pytorch/pytorch/pull/207787))
- Declare the `triton` requirement once in each macOS wheel's metadata instead of once per Python version built before it; the wheels install the same packages as before ([#208654](https://github.com/pytorch/pytorch/pull/208654))

### Test fixes
- Loosen the bf16 tolerance of a ROCm CK SDPA head-dim gradient test ([#207209](https://github.com/pytorch/pytorch/pull/207209))
- Use the MI200 fp16 gradient tolerance in `test_sdpa_rewriter_31` ([#206834](https://github.com/pytorch/pytorch/pull/206834))

### Docs

Docs entries are not published.

- Make installing the Intel GPU driver and then `pip install` the primary path in the Intel GPU Getting Started guide; the XPU owners removed its worksheet entry ([#206706](https://github.com/pytorch/pytorch/pull/206706))
- Refine the Nova Lake S platform name in the Intel GPU guide, a follow-up to #206773 ([#208389](https://github.com/pytorch/pytorch/pull/208389))
- Fix the docs redirects for pages that moved out of `export/` and `compile/`, which led to 404 pages ([#209198](https://github.com/pytorch/pytorch/pull/209198))

### Fixes for changes new in 2.16
- Fix the bfloat16 `amin`/`amax`/`max(dim)`/`min(dim)` slowdown on MPS introduced by #200929, which is new in 2.16 ([#206241](https://github.com/pytorch/pytorch/pull/206241))
- Fix `torch.cuda.HostMemPool` (#200762, new in 2.16) not releasing a pool when a thread exits with an open route on Windows ([#208410](https://github.com/pytorch/pytorch/pull/208410))
- Fix ops with different input and output dtypes failing with "Required aspect fp64 is not supported on the device" on Intel GPUs without fp64, such as the Arc A770, a regression from #204075, which is new in 2.16 ([#208787](https://github.com/pytorch/pytorch/pull/208787))

### Reverts on release/2.16
- Revert "Generalize ensureDeviceGuardSet to any device type": revert of #206196 on release/2.16; it has no entry ([#207578](https://github.com/pytorch/pytorch/pull/207578))
- Revert "Use torch.finfo(dtype).eps as F.normalize's default eps": revert of #204410 on release/2.16; its entry moved to not user facing ([#207626](https://github.com/pytorch/pytorch/pull/207626))

## not cherry-picked

- #206889 (mimalloc 2.5.4): its release PR #207186 was closed without merging, and a release manager suggested 2.17 for it on the tracker.

## pending on the tracker (as of 2026-12-11)

None.

Re-run the cherry-pick phase (`/draft-release-notes 2.16.0 --refresh`) after new cherry-picks land.
