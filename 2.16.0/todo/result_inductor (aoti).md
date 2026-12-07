
# Release notes worksheet: inductor (aoti)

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

## inductor (aoti)
### bc breaking
### deprecation
### new features
- [AOTI] Add a CUDA graph manager to the AOTI runtime ([#202228](https://github.com/pytorch/pytorch/pull/202228))
- [AOTI] Add aot_inductor.cudagraphs to check a model can be captured ([#202229](https://github.com/pytorch/pytorch/pull/202229))
- [AOTI][refactor] Share run()'s checkout code in the container and runner ([#202230](https://github.com/pytorch/pytorch/pull/202230))
- [AOTI] Add a C API to run models as CUDA graphs ([#202231](https://github.com/pytorch/pytorch/pull/202231))
### improvements
- [AOTI] Prefer shared memory to L1 for kernels that use more than 48 KB ([#201488](https://github.com/pytorch/pytorch/pull/201488))
- [codemod] Use c10::irange for simple loops in torch/csrc and torch/nativert (#201959) ([#201959](https://github.com/pytorch/pytorch/pull/201959))
- [MPS] Add adaptive_avg_pool3d ([#201754](https://github.com/pytorch/pytorch/pull/201754))
- [AOTI] Add a C shim for bmm.dtype_out ([#202979](https://github.com/pytorch/pytorch/pull/202979))
- [AOTI] Free unused fallback kernel outputs right after the call ([#202963](https://github.com/pytorch/pytorch/pull/202963))
- [c10] Migrate caffe2 callers of c10::starts_with/ends_with to std::string_view members (#203864) ([#203864](https://github.com/pytorch/pytorch/pull/203864))
- [MPS] Expose Metal SDPA kernels as the memory efficient attention backend ([#202957](https://github.com/pytorch/pytorch/pull/202957))
### bug fixes
- [AOTI] Preserve strides of runtime-constant-folded views (#199817) ([#199817](https://github.com/pytorch/pytorch/pull/199817))
- [AOTI] Restore the active constants when an inactive refold fails ([#202479](https://github.com/pytorch/pytorch/pull/202479))
- [inductor] Do not launch kernels with device asserts during compile-time autotuning ([#202931](https://github.com/pytorch/pytorch/pull/202931))
- [inductor] Emit input asserts in graph partitions ([#203579](https://github.com/pytorch/pytorch/pull/203579))
- [AOTInductor] Preserve captured view handles across while_loop subgraphs ([#205730](https://github.com/pytorch/pytorch/pull/205730))
- [AOTI] Name per-cubin fallback objects per kernel ([#205876](https://github.com/pytorch/pytorch/pull/205876))
### performance
### docs
### devs
### Untopiced
- [XPU][_weight_int4pack_mm_with_scales_and_zeros] Support bf16/fp16 activations with fp32 scales ([#194692](https://github.com/pytorch/pytorch/pull/194692))
- Fix shared JSON race in AOTI package loading (#201261) ([#201261](https://github.com/pytorch/pytorch/pull/201261))
- [AOTI][refactor] Extract the model pool into a class in model_container.h ([#201507](https://github.com/pytorch/pytorch/pull/201507))
- [AOTI][refactor] Move the model pool into its own header ([#201508](https://github.com/pytorch/pytorch/pull/201508))
- [AOTI][refactor] Make the model pool own its models ([#201684](https://github.com/pytorch/pytorch/pull/201684))
- [AOTI] Keep concurrent run() calls from starving swap_constant_buffer() (#201827) ([#201827](https://github.com/pytorch/pytorch/pull/201827))
- [AOTI][refactor] Rename the pool's pending state to in_flight ([#202055](https://github.com/pytorch/pytorch/pull/202055))
- [AOTI] Copy constants through pinned staging by default on ROCm (#204193) ([#204193](https://github.com/pytorch/pytorch/pull/204193))
- [AOTI] Support PrivateUse1 devices in the model.so runtime ([#204396](https://github.com/pytorch/pytorch/pull/204396))
- [AOTI] Reclaim finished runs oldest first on aarch64 too ([#205304](https://github.com/pytorch/pytorch/pull/205304))
- [AOTI][Windows] Unload the model library before removing the package extraction dir ([#205829](https://github.com/pytorch/pytorch/pull/205829))
- [Stable ABI] add common ops used within vLLM's DeepGEMM ([#205765](https://github.com/pytorch/pytorch/pull/205765))
### not user facing
- [module-level kernels] inductor: define Triton kernels as module-level code under triton.module_level_kernels ([#200490](https://github.com/pytorch/pytorch/pull/200490))
- [dynamo] Support backend TensorDescriptor factories ([#193971](https://github.com/pytorch/pytorch/pull/193971))
- [module-level kernels] inductor: keep Triton kernels as source strings under cpp_wrapper and fx_wrapper ([#200498](https://github.com/pytorch/pytorch/pull/200498))
- [AOTI] Add CUDA graph capture to the C shim ([#202227](https://github.com/pytorch/pytorch/pull/202227))
- Don't materialize conj/neg views in generated c_shim_aten shims ([#202917](https://github.com/pytorch/pytorch/pull/202917))
- [inductor] Fix PrecomputedGrid match for pipelining-disabled retry (#203016) ([#203016](https://github.com/pytorch/pytorch/pull/203016))
- [AOTI][MTIA] Add MTIA device type to the AOTI shim and C++ wrapper codegen (#203061) ([#203061](https://github.com/pytorch/pytorch/pull/203061))
- [inductor] Fix PrecomputedGrid match for pipelining-disabled retry (#203016) ([#203016](https://github.com/pytorch/pytorch/pull/203016))
- [dynamo][test] Enable activation checkpointing tests on non-CUDA accelerators (e.g. TPU) ([#201783](https://github.com/pytorch/pytorch/pull/201783))
- [AOTI] Fuse the CUDA graph manager's input and output copies ([#203116](https://github.com/pytorch/pytorch/pull/203116))
- Register triangular_solve_out variant on XPU and enable skipped tests. ([#198639](https://github.com/pytorch/pytorch/pull/198639))
- [AOTI] Run the primary model in run_single_threaded() ([#205303](https://github.com/pytorch/pytorch/pull/205303))
- [Testcase Refactoring] Refactor custom partitioner fn tests with hw_classification ([#192339](https://github.com/pytorch/pytorch/pull/192339))
- Don't materialize conj/neg views in more device C shims ([#202921](https://github.com/pytorch/pytorch/pull/202921))
- [Inductor] Fix Hopper strided-block tests for tensor descriptors (#204536) ([#204536](https://github.com/pytorch/pytorch/pull/204536))
- [AOTI][refactor] Check models out of the pool through an RAII lease ([#205305](https://github.com/pytorch/pytorch/pull/205305))
- [mkldnn][22/N] Remove the ideep submodule ([#206277](https://github.com/pytorch/pytorch/pull/206277))
### security
