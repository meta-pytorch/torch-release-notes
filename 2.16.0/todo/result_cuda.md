
# Release notes worksheet: cuda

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

## cuda
### bc breaking
- [CUDA] Accurate exponential_ tails: build -log(1-u) from raw Philox bits (fixes multinomial bias for p < ~1e-7) ([#202464](https://github.com/pytorch/pytorch/pull/202464))
### deprecation
### new features
- [GDS] Fix race condition in test_cuda GDS tests, add stream-ordered async load/save_storage API, enable GDS tests when compat mode available ([#197571](https://github.com/pytorch/pytorch/pull/197571))
### improvements
- Reject shell dtype casts in TensorIterator on every device ([#205864](https://github.com/pytorch/pytorch/pull/205864))
### bug fixes
- Make _CudaDeviceProperties clock rates query their own device ([#199969](https://github.com/pytorch/pytorch/pull/199969))
- [CUDA] Use 64-bit index within a slice in max_pool3d ([#202360](https://github.com/pytorch/pytorch/pull/202360))
- [CUDA] Fix dropout Philox offset under-reservation for vectorized kernels ([#202606](https://github.com/pytorch/pytorch/pull/202606))
- Fix int32 plane offset overflow in adaptive_max_pool2d CUDA kernels ([#198496](https://github.com/pytorch/pytorch/pull/198496))
### performance
- Fix CUDA short-row scan launch configuration ([#199598](https://github.com/pytorch/pytorch/pull/199598))
- Use vectorized kernels for index_copy ([#201814](https://github.com/pytorch/pytorch/pull/201814))
- [ATen] Pack short rows per block and cap the grid of the vectorized gather kernel ([#203249](https://github.com/pytorch/pytorch/pull/203249))
### docs
### devs
### Untopiced
- Fix shared-memory race in embedding_backward_feature_kernel ([#199569](https://github.com/pytorch/pytorch/pull/199569))
- Fix CUDA split_with_sizes_copy crash on empty inputs ([#199732](https://github.com/pytorch/pytorch/pull/199732))
- Fix missing cp.async drain in memory-efficient attention backward kernel ([#199775](https://github.com/pytorch/pytorch/pull/199775))
- [CUDA] Add localized CUDA allocator ([#199127](https://github.com/pytorch/pytorch/pull/199127))
- [CUDA] Add fork/join execution on CUDA streams ([#199128](https://github.com/pytorch/pytorch/pull/199128))
- [CUDA] Serialize green-context stream-pool initialization ([#199129](https://github.com/pytorch/pytorch/pull/199129))
- [CUDA] Document NVML-based localization support query limitations w.r.t. MPS ([#199130](https://github.com/pytorch/pytorch/pull/199130))
- [CUDA] Add Python-callable MemPool allocators ([#199638](https://github.com/pytorch/pytorch/pull/199638))
- Restore expandable segments at a recorded address ([#199076](https://github.com/pytorch/pytorch/pull/199076))
- [CUDA] Pass device and stream to Python MemPool callbacks ([#200427](https://github.com/pytorch/pytorch/pull/200427))
- [cuda] Release GIL during UntypedStorage.copy_ ([#200489](https://github.com/pytorch/pytorch/pull/200489))
- [CUDA] Migrate UVM MemPool to Python Allocator ([#199639](https://github.com/pytorch/pytorch/pull/199639))
- Launch only the warps a narrow row needs in vectorized layer/RMS norm forward ([#200593](https://github.com/pytorch/pytorch/pull/200593))
- [cudaMallocAsync] Support torch.cuda.MemPool lifecycle ([#192464](https://github.com/pytorch/pytorch/pull/192464))
- [CUDA][avgpool2d] Scope sm10x launch-bounds fix to architecture, not dtype ([#200164](https://github.com/pytorch/pytorch/pull/200164))
- Delete the never-instantiated apply1 machinery in CUDAApplyUtils ([#195676](https://github.com/pytorch/pytorch/pull/195676))
- Make the int4mm sm_80 requirement an actual runtime check ([#195697](https://github.com/pytorch/pytorch/pull/195697))
- Fix sort and topk for dimensions longer than INT_MAX ([#197470](https://github.com/pytorch/pytorch/pull/197470))
- [CUDA] fix race in `ref_counter_handle` in CUDA IPC ([#202131](https://github.com/pytorch/pytorch/pull/202131))
- Retry cuBLAS handle creation on allocation failure ([#201732](https://github.com/pytorch/pytorch/pull/201732))
- Guard the mask read in masked softmax_warp_backward ([#203045](https://github.com/pytorch/pytorch/pull/203045))
- Index from the base pointer in vol2col, im2col and depthwise conv3d ([#203141](https://github.com/pytorch/pytorch/pull/203141))
- [CUDA] Reuse blocks across conditional primary streams ([#192098](https://github.com/pytorch/pytorch/pull/192098))
- Pad packed fp16/bf16 atomic adds with -0.0 ([#203243](https://github.com/pytorch/pytorch/pull/203243))
- [SDPA] Fix 32-bit key/value offset overflow in mem-efficient attention ([#203345](https://github.com/pytorch/pytorch/pull/203345))
- Fix warning in CUDA build about unused static function ([#204091](https://github.com/pytorch/pytorch/pull/204091))
- Release the extra pool references taken by CUDA graph conditional nodes ([#201639](https://github.com/pytorch/pytorch/pull/201639))
- [ROCm] Build int4mm WMMA path for gfx1250-strict ([#205584](https://github.com/pytorch/pytorch/pull/205584))
- [CachingHostAllocator] Call free_block outside allocator locks ([#200733](https://github.com/pytorch/pytorch/pull/200733))
- [CUDA] Build LocalizedAllocator on improved Python allocator api ([#205928](https://github.com/pytorch/pytorch/pull/205928))
### not user facing
- Vectorize inner-contiguous strided CUDA copies with 16-byte chunks ([#199986](https://github.com/pytorch/pytorch/pull/199986))
- Vectorize inner-contiguous strided CUDA copies with 16-byte chunks ([#199986](https://github.com/pytorch/pytorch/pull/199986))
- Clean up dead code ([#204259](https://github.com/pytorch/pytorch/pull/204259))
### security
