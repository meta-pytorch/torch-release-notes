
# Release notes worksheet: rocm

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

## rocm
### bc breaking
- [ROCm] Reuse a per-stream handle only on the stream it ran on (#202678) ([#202678](https://github.com/pytorch/pytorch/pull/202678))
### deprecation
### new features
### improvements
### bug fixes
### performance
- [ROCm] FlyDSL TopK: Make radix row length dynamic ([#205550](https://github.com/pytorch/pytorch/pull/205550))
### docs
### devs
### Untopiced
- [Reland] [ROCm] Reject unregistered host pointers in getDeviceFromPtr ([#198678](https://github.com/pytorch/pytorch/pull/198678))
- [ROCm] Fix hipify skipping sources under Windows subst drives/symlinks in CUDAExtension ([#194641](https://github.com/pytorch/pytorch/pull/194641))
- [ROCm] Batch the single-block topk gather and shorten its warp scan ([#199848](https://github.com/pytorch/pytorch/pull/199848))
- [ROCm] Allow gfx1250 to prefer hipBLASLt with newer runtimes ([#199879](https://github.com/pytorch/pytorch/pull/199879))
- [ROCm] Return power_draw in milliwatts ([#197553](https://github.com/pytorch/pytorch/pull/197553))
- [ROCm] Stop hipify from rewriting std:: math to the global namespace ([#200419](https://github.com/pytorch/pytorch/pull/200419))
- [ROCm][Windows] Install libomp140.x86_64.dll into scikit-build ROCm wheels ([#191629](https://github.com/pytorch/pytorch/pull/191629))
- [ROCm][Windows] Install aotriton_v2.dll and liblzma.dll into scikit-build ROCm wheels ([#200931](https://github.com/pytorch/pytorch/pull/200931))
- [ROCm] Fix hipify path handling on Windows ([#199665](https://github.com/pytorch/pytorch/pull/199665))
- [ROCm] Unify MX swizzle shape checks for scaled_mm v1 and v2 ([#201012](https://github.com/pytorch/pytorch/pull/201012))
- [ROCm] Consolidate CK GEMM allow-list ([#201113](https://github.com/pytorch/pytorch/pull/201113))
- [ROCm] TunableOp: don't fail when hipBLASLt has no kernels for the device ([#200850](https://github.com/pytorch/pytorch/pull/200850))
- [ROCm] Use MIOpen immediate mode for convs first seen in graph capture ([#201481](https://github.com/pytorch/pytorch/pull/201481))
- [ROCm] Use a narrower unroll for short remainders in vectorized_elementwise_kernel ([#202197](https://github.com/pytorch/pytorch/pull/202197))
- [ROCm] Do not pass /usr/include to HIP extension builds ([#202518](https://github.com/pytorch/pytorch/pull/202518))
- [ROCm] Sort a copy of bool inputs instead of normalizing them in place ([#202517](https://github.com/pytorch/pytorch/pull/202517))
- [ROCm] Add gfx1170/gfx1171 to hipBLASLt and scaled_mm arch lists ([#200757](https://github.com/pytorch/pytorch/pull/200757))
- [ROCm] Skip the aiter asm FA backward at seqlen_q == 1 in CK SDPA ([#202097](https://github.com/pytorch/pytorch/pull/202097))
- [ROCm][kineto] Fix segfault at exit with a profiler session still open ([#202665](https://github.com/pytorch/pytorch/pull/202665))
- [ROCm][kineto] Wait for in-flight kernel dispatch records when stopping ([#202758](https://github.com/pytorch/pytorch/pull/202758))
- [ROCm] Do not round inputs to the output dtype in vectorized_templated_elementwise_kernel ([#202782](https://github.com/pytorch/pytorch/pull/202782))
- [ROCm] Statically typed, narrower remainder in vectorized_templated_elementwise_kernel ([#202201](https://github.com/pytorch/pytorch/pull/202201))
- [ROCm] Keep an already-set HIP compiler in LoadHIP ([#201449](https://github.com/pytorch/pytorch/pull/201449))
- [ROCm] Match visible-device UUIDs against amdsmi's hip_uuid ([#202811](https://github.com/pytorch/pytorch/pull/202811))
- [ROCm][Windows] Keep MSVC extra_cflags off the hipcc command line in JIT builds ([#202503](https://github.com/pytorch/pytorch/pull/202503))
- [ROCm] Enable hipBLASLt rowwise probes on Windows ROCm ([#201712](https://github.com/pytorch/pytorch/pull/201712))
- [ROCm] Remove the ROCm clone_input override in CuFFTPlanCache ([#199834](https://github.com/pytorch/pytorch/pull/199834))
- [ROCm] Add opt-in CK SDPA build for gfx11 (RDNA3, RDNA3.5) ([#203095](https://github.com/pytorch/pytorch/pull/203095))
- [ROCm] Bump to AOTriton 0.15b ([#204115](https://github.com/pytorch/pytorch/pull/204115))
- [ROCm] Don't allocate an unused dense dbias in the CK flash-attention backward ([#204651](https://github.com/pytorch/pytorch/pull/204651))
- [ROCm] Fix gfx117X int4mm WMMA selection ([#205176](https://github.com/pytorch/pytorch/pull/205176))
- [ROCm] Fix CK mem-eff attention dropout seed/offset, drop forward fills ([#204756](https://github.com/pytorch/pytorch/pull/204756))
- [ROCm] Use top-left causal mask in CK memory-efficient attention ([#204400](https://github.com/pytorch/pytorch/pull/204400))
- [ROCm] Cap the MIOpen Find workspace at the largest allocatable block ([#205528](https://github.com/pytorch/pytorch/pull/205528))
- [ROCm] Respect node priority in CUDA graph instantiate on ROCm 10.2+ ([#205744](https://github.com/pytorch/pytorch/pull/205744))
- [ROCm] Row-parallel last-dim and 1-D cumsum / cumprod on gfx950 and gfx1250 ([#206268](https://github.com/pytorch/pytorch/pull/206268))
### not user facing
- [ROCm] Keep torch_hip linked into LibTorch C++ programs on Windows ([#201445](https://github.com/pytorch/pytorch/pull/201445))
- [ROCm][Windows] Fix ROCm Windows profiler-dependent tests ([#202047](https://github.com/pytorch/pytorch/pull/202047))
- Fix batched eig test ordering ([#202067](https://github.com/pytorch/pytorch/pull/202067))
- [ROCm] Support CUDAExtension(dlink=True) via -fgpu-rdc and hipcc link ([#203468](https://github.com/pytorch/pytorch/pull/203468))
- [ROCm] Bump trunk ROCm version to 10.2 ([#201967](https://github.com/pytorch/pytorch/pull/201967))
- [ROCm] Bump trunk ROCm version to 10.2 ([#201967](https://github.com/pytorch/pytorch/pull/201967))
### security
