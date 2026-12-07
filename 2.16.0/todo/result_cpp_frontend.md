
# Release notes worksheet: cpp_frontend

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

## cpp_frontend
### bc breaking
- Don't include ATen/Context.h from generated per-operator headers ([#200676](https://github.com/pytorch/pytorch/pull/200676))
- Declare has_denorm of the float8 numeric_limits as a float_denorm_style ([#204209](https://github.com/pytorch/pytorch/pull/204209))
- Declare has_denorm of the float8 numeric_limits as a float_denorm_style ([#204209](https://github.com/pytorch/pytorch/pull/204209))
- Preserve Generator Python wrappers through GeneratorImpl ([#205951](https://github.com/pytorch/pytorch/pull/205951))
### deprecation
### new features
- Make the in-process fast symbolizer the default for C++ stack traces ([#195800](https://github.com/pytorch/pytorch/pull/195800))
- Add PrivateUse1 hook to customize DLPack device metadata ([#206675](https://github.com/pytorch/pytorch/pull/206675))
### improvements
- c10 SmallBuffer: add C10_LIFETIMEBOUND to element accessors ([#201646](https://github.com/pytorch/pytorch/pull/201646))
- c10 ExclusivelyOwned: add C10_LIFETIMEBOUND to accessors ([#201645](https://github.com/pytorch/pytorch/pull/201645))
- c10 SmallVector: add C10_LIFETIMEBOUND to element accessors (#201647) ([#201647](https://github.com/pytorch/pytorch/pull/201647))
- c10 ArrayRef: add C10_LIFETIMEBOUND to SmallVector ctor and makeArrayRef (#201648) ([#201648](https://github.com/pytorch/pytorch/pull/201648))
- Remove unreachable `break`s in ATen `Convolution.cpp` ([#201961](https://github.com/pytorch/pytorch/pull/201961))
- [codemod] Use c10::irange for simple loops in c10 and ATen core (#201953) ([#201953](https://github.com/pytorch/pytorch/pull/201953))
- [pytorch] Preserve scalar integer wrapping before strict conversion (#202111) ([#202111](https://github.com/pytorch/pytorch/pull/202111))
- [codemod] Use c10::irange for simple loops in ATen native ops (#201958) ([#201958](https://github.com/pytorch/pytorch/pull/201958))
- Reverts a c10::irange loop that doesn't work in some environments (#202429) ([#202429](https://github.com/pytorch/pytorch/pull/202429))
- [unused-const-variable][pytorch] Scope the cuDNN frontend threshold to its use (#203292) ([#203292](https://github.com/pytorch/pytorch/pull/203292))
- [Stable ABI] Add Tensor.is_conj(), Tensor.is_neg(), and Tensor.is_inference() ([#203726](https://github.com/pytorch/pytorch/pull/203726))
- [pytorch] Make checked integer conversion strict after caller preparation ([#204274](https://github.com/pytorch/pytorch/pull/204274))
- Replace `c10::string_view` with `std::string_view` in many places. (#203204) ([#203204](https://github.com/pytorch/pytorch/pull/203204))
- [c10] Remove now-unused pre-C++20 c10::starts_with/ends_with shims (#204480) ([#204480](https://github.com/pytorch/pytorch/pull/204480))
- [pytorch] Remove C10 string-view aliases and legacy wrapper ([#204637](https://github.com/pytorch/pytorch/pull/204637))
- [c++23] Clamp values_per_thread for non-bf16 index_add long passes (#204467) ([#204467](https://github.com/pytorch/pytorch/pull/204467))
- [stable] Add Layout conversion to/from Python objects ([#205952](https://github.com/pytorch/pytorch/pull/205952))
- [stable] Add MemoryFormat conversion to/from Python objects ([#205953](https://github.com/pytorch/pytorch/pull/205953))
- [stable] Add bool/int64_t/double conversion to/from Python objects ([#205954](https://github.com/pytorch/pytorch/pull/205954))
- [stable] Add string conversion to/from Python objects + add docs ([#205955](https://github.com/pytorch/pytorch/pull/205955))
- [stable] Add string conversion to/from Python objects + add docs ([#205955](https://github.com/pytorch/pytorch/pull/205955))
- [stable] Add generic from_pyobject/to_pyobject with std::optional support ([#205956](https://github.com/pytorch/pytorch/pull/205956))
- [stable] Add std::vector/HeaderOnlyArrayRef conversion to/from Python objects ([#205957](https://github.com/pytorch/pytorch/pull/205957))
- [stable] Add Generator conversion to/from Python objects ([#205958](https://github.com/pytorch/pytorch/pull/205958))
### bug fixes
### performance
- Back stable zero_/copy_/clone/new_empty/new_zeros with existing C shims ([#202918](https://github.com/pytorch/pytorch/pull/202918))
### docs
### devs
### Untopiced
- Mark unused parameters in torch/csrc/api ([#199460](https://github.com/pytorch/pytorch/pull/199460))
- [Stable ABI] Add operator<< for HeaderOnlyArrayRef ([#200425](https://github.com/pytorch/pytorch/pull/200425))
- [Stable-ABI] Add torch::stable::masked_select. ([#198048](https://github.com/pytorch/pytorch/pull/198048))
- [Stable-ABI] Move acc_type into torch::headeronly. ([#199203](https://github.com/pytorch/pytorch/pull/199203))
- [Stable-ABI] Add torch::stable::mm_out and bmm_out. ([#197441](https://github.com/pytorch/pytorch/pull/197441))
- [Stable-ABI] Add torch::stable::flip. ([#197594](https://github.com/pytorch/pytorch/pull/197594))
- [Stable-ABI] Add torch::stable::from_file. ([#198263](https://github.com/pytorch/pytorch/pull/198263))
- [Stable-ABI] Add STABLE_TORCH_WARN and STABLE_TORCH_WARN_ONCE macros ([#200065](https://github.com/pytorch/pytorch/pull/200065))
- Memoize expensive pushGlobal() calls that run per-tensor in Pickler (#202672) ([#202672](https://github.com/pytorch/pytorch/pull/202672))
- [headeronly] Moved TransposeType to torch/headeronly ([#204244](https://github.com/pytorch/pytorch/pull/204244))
- Migrate Math.h and zmath.h to header only ([#195038](https://github.com/pytorch/pytorch/pull/195038))
- [Stable ABI] Add cpublas shims ([#204470](https://github.com/pytorch/pytorch/pull/204470))
- Add ABI-stable InferenceMode guard ([#205395](https://github.com/pytorch/pytorch/pull/205395))
- [Stable ABI] Add stable C shims to get the get_cpu_capabilities ([#206496](https://github.com/pytorch/pytorch/pull/206496))
- Document torch::stable::Generator in the Stable ABI reference ([#206512](https://github.com/pytorch/pytorch/pull/206512))
- [Stable ABI] Add a setup flag to the CUDA BLAS handle shim ([#206529](https://github.com/pytorch/pytorch/pull/206529))
- [stable] Support MTIA in DeviceType conversions ([#205835](https://github.com/pytorch/pytorch/pull/205835))
### not user facing
- [c10] Mark `c10::safe_conv` `[[nodiscard]]` ([#199779](https://github.com/pytorch/pytorch/pull/199779))
- [ROCm] Use ASSERT_NEAR for final LSTM states in BidirectionalLSTMReverseForward ([#199922](https://github.com/pytorch/pytorch/pull/199922))
- Use bool masks in indexing tests that aren't about uint8 ([#201373](https://github.com/pytorch/pytorch/pull/201373))
### security
