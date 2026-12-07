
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
- Generated per-operator headers (`ATen/ops/<op>.h`) no longer include `ATen/Context.h` ([#200676](https://github.com/pytorch/pytorch/pull/200676))

  Every per-operator header pulled in `ATen/Context.h` without using it, so nearly every kernel recompiled whenever `Context.h` changed. `ATen/Functions.h` and `ATen/ATen.h` still include it, so code that uses those headers is unaffected. Out-of-tree code that includes only `ATen/ops/*.h` and uses `at::globalContext()` (or other `Context.h` declarations) now fails with `error: 'globalContext' is not a member of 'at'`. Include `ATen/Context.h` explicitly; this also works with 2.15.

  Version 2.15:
  ```cpp
  #include <ATen/ops/add.h>
  bool f() { return at::globalContext().deterministicAlgorithms(); }  // compiles
  ```

  Version 2.16:
  ```cpp
  #include <ATen/ops/add.h>
  bool f() { return at::globalContext().deterministicAlgorithms(); }
  // error: 'globalContext' is not a member of 'at'

  #include <ATen/Context.h>  // add this
  #include <ATen/ops/add.h>
  bool f() { return at::globalContext().deterministicAlgorithms(); }  // compiles
  ```
- `std::numeric_limits<c10::Float8_*>::has_denorm` is now a `std::float_denorm_style` instead of a `bool` ([#204209](https://github.com/pytorch/pytorch/pull/204209))

  This matches the C++ standard and `float`, `c10::Half` and `c10::BFloat16`: formats with denormals report `std::denorm_present` and `Float8_e8m0fnu` reports `std::denorm_absent`. Most uses behave the same (`if (L::has_denorm)`, `L::has_denorm == std::denorm_present`). Some do not: `std::cout << std::boolalpha << L::has_denorm` prints `1` instead of `true`; overload resolution can pick `f(int)` over `f(bool)` or become ambiguous; and `std::max(L::has_denorm, false)`, `std::format("{}", L::has_denorm)` and checks that its type is `bool` no longer compile. Code that must build against both old and new headers can write `L::has_denorm == std::denorm_present` or `static_cast<bool>(L::has_denorm)`. `std::numeric_limits<c10::Float8_e8m0fnu>::denorm_min()` is new and returns `min()`.

  Version 2.15:
  ```cpp
  using L = std::numeric_limits<c10::Float8_e4m3fn>;
  std::cout << std::boolalpha << L::has_denorm;                        // true
  static_assert(std::is_same_v<decltype(L::has_denorm), const bool>);  // compiles
  ```

  Version 2.16:
  ```cpp
  using L = std::numeric_limits<c10::Float8_e4m3fn>;
  std::cout << std::boolalpha << L::has_denorm;                        // 1
  static_assert(std::is_same_v<decltype(L::has_denorm), const bool>);  // error: static assertion failed
  std::cout << (L::has_denorm == std::denorm_present);                 // true, on both versions
  ```
- Each `GeneratorImpl` now owns one canonical Python `torch.Generator` wrapper, and `GeneratorImpl::set_pyobj()` and `at::Generator::set_pyobj()` are removed ([#205951](https://github.com/pytorch/pytorch/pull/205951))

  Generators now keep their Python wrapper the way storages do. A generator that goes through C++ and back to Python returns the same Python object, with its subclass and Python attributes, instead of a new plain `torch.Generator`. This fixes a lifetime bug in the old wrapper cache. The protected `GeneratorImpl::pyobj_` field is replaced by `pyobj_slot_`, so extensions and out-of-tree backends that touch it must be rebuilt against the 2.16 headers. Python bindings that called `set_pyobj()` must clear the slot only when it holds their own wrapper. For an undefined generator, `THPGenerator_initDefaultGenerator` now returns `None` instead of an empty wrapper.

  Version 2.15:
  ```python
  >>> with torch.library._scoped_library("mylib", "FRAGMENT") as lib:
  ...     lib.define("identity(Generator g) -> Generator")
  ...     lib.impl("identity", lambda g: g, "CompositeExplicitAutograd")
  ...     class MyGenerator(torch.Generator): pass
  ...     g = MyGenerator(); g.tag = "mine"
  ...     out = torch.ops.mylib.identity(g)
  ...     print(out is g, type(out).__name__, getattr(out, "tag", None))
  False Generator None
  ```
  ```cpp
  // Python binding teardown
  if (self->cdata.defined()) {
    self->cdata.set_pyobj(nullptr);
    self->cdata.~Generator();
  }
  Py_TYPE(_self)->tp_free(_self);
  ```

  Version 2.16:
  ```python
  >>> # same code as above
  True MyGenerator mine
  ```
  ```cpp
  // error: 'struct at::Generator' has no member named 'set_pyobj'
  // Replacement, for a wrapper that supports weakrefs:
  if (self->cdata.defined()) {
    auto* slot = self->cdata.unsafeGetGeneratorImpl()->pyobj_slot();
    if (slot->load_pyobj() == _self) {
      TORCH_INTERNAL_ASSERT(self->cdata.getIntrusivePtr().use_count() == 1);
      slot->clear();
    }
  }
  PyObject_ClearWeakRefs(_self);
  self->cdata.~Generator();
  Py_TYPE(_self)->tp_free(_self);
  ```
  <!-- REVIEW: the 2.16 replacement compiles against the RC headers but was not run as a real Python type's dealloc; please check it with an out-of-tree backend. -->
- `c10::checked_convert` now rejects negative integers converted to unsigned integer types instead of wrapping them ([#204274](https://github.com/pytorch/pytorch/pull/204274))

  Previously, for example, `c10::checked_convert<uint8_t, int64_t>(-1, "uint8_t")` returned 255. It now throws the usual overflow error, `value cannot be converted to type uint8_t without overflow`. Conversions involving `bool`, floating-point or complex types are unchanged. Python behavior is unchanged: `Scalar` and Python scalar conversions, which rely on wrapping (for example `torch.full((1,), -1, dtype=torch.uint8)` still gives 255), now use the new `c10::unsafe_wrapping_convert` ([#202111](https://github.com/pytorch/pytorch/pull/202111)). C++ code that relies on wrapping should use `c10::unsafe_wrapping_convert` or `static_cast`. Code that only checks integer ranges can use the shorter `c10::safe_conv`.

  Version 2.15:
  ```cpp
  c10::checked_convert<uint8_t, int64_t>(-1, "uint8_t");  // 255
  ```

  Version 2.16:
  ```cpp
  c10::checked_convert<uint8_t, int64_t>(-1, "uint8_t");
  // throws: value cannot be converted to type uint8_t without overflow
  c10::unsafe_wrapping_convert<uint8_t, int64_t>(-1, "uint8_t");  // 255
  ```
- Remove `c10::string_view`, `c10::c10_string_view`, `c10::basic_string_view`, `c10::starts_with` and `c10::ends_with` ([#203204](https://github.com/pytorch/pytorch/pull/203204), [#204480](https://github.com/pytorch/pytorch/pull/204480), [#204637](https://github.com/pytorch/pytorch/pull/204637))

  These were pre-C++20 shims. PyTorch now uses `std::string_view` and its `starts_with`/`ends_with` members. Code that uses the removed names fails with `error: 'string_view' is not a member of 'c10'` or `error: 'starts_with' is not a member of 'c10'`. Use `std::string_view` and its member functions instead, which also work with 2.15 headers.

  Version 2.15:
  ```cpp
  #include <c10/util/string_view.h>
  bool f() { c10::string_view s = "torch"; return c10::starts_with(s, "to"); }
  ```

  Version 2.16:
  ```cpp
  #include <string_view>
  bool f() { std::string_view s = "torch"; return s.starts_with("to"); }
  ```
- `at::AccumulateType` and `at::AccumulateTypeDevice` can no longer be specialized inside `namespace at` ([#199203](https://github.com/pytorch/pytorch/pull/199203))

  The accumulate-type traits (`acc_type`, `acc_type_device`, `AccumulateType`, `AccumulateTypeDevice`) moved to `torch::headeronly` so that stable-ABI extensions can use them, and the `at::` names are now using-declarations. Specializing them in `namespace at` fails with `error: specialization of 'template<class T, c10::DeviceType D> struct torch::headeronly::AccumulateTypeDevice' in different namespace`. Specialize the `torch::headeronly` name instead; that name does not exist in 2.15.

  Version 2.15:
  ```cpp
  namespace at {
  template <>
  struct AccumulateTypeDevice<MyType, c10::DeviceType::CPU> { using type = double; };
  }
  ```

  Version 2.16:
  ```cpp
  template <>
  struct torch::headeronly::AccumulateTypeDevice<MyType, c10::DeviceType::CPU> { using type = double; };
  ```
### deprecation
### new features
- Add stable ABI ops `torch::stable::mm_out`, `bmm_out`, `flip`, `masked_select` and `from_file` ([#197441](https://github.com/pytorch/pytorch/pull/197441), [#197594](https://github.com/pytorch/pytorch/pull/197594), [#198048](https://github.com/pytorch/pytorch/pull/198048), [#198263](https://github.com/pytorch/pytorch/pull/198263))
- Add `Tensor::is_conj()`, `is_neg()` and `is_inference()` to the stable ABI ([#203726](https://github.com/pytorch/pytorch/pull/203726))
- Add `STABLE_TORCH_WARN` and `STABLE_TORCH_WARN_ONCE` macros to the stable ABI ([#200065](https://github.com/pytorch/pytorch/pull/200065))
- Add `torch::stable::InferenceMode`, an ABI-stable counterpart of `c10::InferenceMode` ([#205395](https://github.com/pytorch/pytorch/pull/205395))
- Add `torch::stable::cpublas` with `brgemm`, `brgemm_release`, `gemm_no_downcast_stub` and `could_pack`, and `torch::stable::cpu::get_cpu_capability` ([#204470](https://github.com/pytorch/pytorch/pull/204470), [#206496](https://github.com/pytorch/pytorch/pull/206496))
- Add a stable C shim for the CUDA BLAS handle that takes a setup flag, plus a wrapper that picks the right shim for the target version ([#206529](https://github.com/pytorch/pytorch/pull/206529))
- Add stable ABI conversions to and from Python objects for `torch.layout`, `torch.memory_format`, `bool`, `int64_t`, `double`, strings, `torch.Generator`, `std::vector`/`HeaderOnlyArrayRef` and `std::optional`, through generic `from_pyobject`/`to_pyobject` helpers, so extensions bound with tools such as nanobind can use stable APIs ([#205952](https://github.com/pytorch/pytorch/pull/205952), [#205953](https://github.com/pytorch/pytorch/pull/205953), [#205954](https://github.com/pytorch/pytorch/pull/205954), [#205955](https://github.com/pytorch/pytorch/pull/205955), [#205956](https://github.com/pytorch/pytorch/pull/205956), [#205957](https://github.com/pytorch/pytorch/pull/205957), [#205958](https://github.com/pytorch/pytorch/pull/205958))
- Make more ATen helpers available header-only under `torch/headeronly`: `TransposeType`, `ATen/native/Math.h` and `zmath.h` functions, and `operator<<` for `HeaderOnlyArrayRef` ([#204244](https://github.com/pytorch/pytorch/pull/204244), [#195038](https://github.com/pytorch/pytorch/pull/195038), [#200425](https://github.com/pytorch/pytorch/pull/200425))
- Add `torch::stable::slice` and `torch::stable::empty_strided` to the stable ABI, as direct shims for extensions that target 2.16 and through `torch_call_dispatcher` for extensions that target older versions ([#205574](https://github.com/pytorch/pytorch/pull/205574))
### improvements
- Use the in-process fast symbolizer by default for C++ stack traces, such as those from `TORCH_SHOW_CPP_STACKTRACES=1`. It restores the file and line information that the 2.15 `dladdr` default dropped and runs in about a second. `TORCH_SYMBOLIZE_MODE=dladdr|addr2line|fast` still selects the symbolizer explicitly ([#195800](https://github.com/pytorch/pytorch/pull/195800))
  <!-- REVIEW: the PR is labeled bc breaking; the only change is the default symbolizer and the stack trace text it produces. Confirm improvements is the right section. -->
- Support MTIA in stable ABI `DeviceType` conversions ([#205835](https://github.com/pytorch/pytorch/pull/205835))
- Add `C10_LIFETIMEBOUND` to accessors of `c10::SmallVector`, `c10::SmallBuffer`, `c10::ExclusivelyOwned` and `c10::ArrayRef` construction helpers, so Clang warns about references that dangle from temporaries ([#201645](https://github.com/pytorch/pytorch/pull/201645), [#201646](https://github.com/pytorch/pytorch/pull/201646), [#201647](https://github.com/pytorch/pytorch/pull/201647), [#201648](https://github.com/pytorch/pytorch/pull/201648))
- Add `all`, `equal`, `expand`, `index_fill_`, `median`, `nonzero`, `repeat_interleave` and `roll` to the stable ABI (`torch::stable`) ([#205765](https://github.com/pytorch/pytorch/pull/205765))
- Make `c10::complex` math (the complex `std` overloads and transcendental functions) available header-only through `torch/headeronly`. Extensions that link an older libc10 and reference `c10_complex_math::_detail` symbols may need to be rebuilt ([#195021](https://github.com/pytorch/pytorch/pull/195021))
### bug fixes
- Fix `torch.utils.cpp_extension.load()` failing to compile `.cu` sources on Windows with CUDA 13 (`fatal error C1189: #error: MSVC/cl.exe with traditional preprocessor is used`) by passing MSVC's `/Zc:preprocessor` flag, matching the main PyTorch build ([#188761](https://github.com/pytorch/pytorch/pull/188761))
- Export the `at::meta::` functions of unstructured in-place ops, such as `at::meta::relu_`, `at::meta::masked_fill_` and `at::meta::_index_put_impl_`, from `libtorch_cpu` so C++ code can link against them ([#201651](https://github.com/pytorch/pytorch/pull/201651))
### performance
- Call C shims directly instead of the dispatcher in stable `zero_`, `copy_`, `clone`, `new_empty` and `new_zeros` ([#202918](https://github.com/pytorch/pytorch/pull/202918))
### docs
- Document `torch::stable::Generator` in the stable ABI reference ([#206512](https://github.com/pytorch/pytorch/pull/206512))
- Document the per-call host overhead of the LibTorch stable ABI ([#202438](https://github.com/pytorch/pytorch/pull/202438))
### devs
- Make `c10::complex` support header-only: the complex `std` overloads and transcendental functions move to `torch/headeronly` and are re-exported as `torch::headeronly`, and the private header `c10/util/complex_math.h` is removed. Binaries that reference `c10_complex_math::_detail` symbols may need to be rebuilt ([#195021](https://github.com/pytorch/pytorch/pull/195021))
  <!-- REVIEW: The labels (quantization, releng) contradict the content; confirm cpp_frontend. An earlier land of this PR is in the skip-1 slice; keep only one entry. -->
- Mark the `c10::weak_intrusive_ptr` methods `lock`, `release`, `reclaim`, `reclaim_copy` and `_unsafe_get_target` as `[[nodiscard]]`; C++ code that discards their results now gets a compiler warning, which is an error under `-Werror` ([#190368](https://github.com/pytorch/pytorch/pull/190368))
- Give the `torch::headeronly` APIs in `TensorAccessor.h` and `HeaderOnlyArrayRef.h` hidden symbol visibility on non-Windows platforms (new `HIDDEN_NAMESPACE_BEGIN`/`HIDDEN_NAMESPACE_END` macros), so custom extensions compiled against a libtorch version whose copies of these APIs differ can still be loaded ([#200126](https://github.com/pytorch/pytorch/pull/200126))
- Remove the `__ubsan_ignore_float_divide_by_zero__` macro from the header-only macros (`torch/headeronly/macros/Macros.h`); C++ extensions that use it must define it themselves ([#206316](https://github.com/pytorch/pytorch/pull/206316))
### not user facing
- Mark `c10::safe_conv` `[[nodiscard]]` ([#199779](https://github.com/pytorch/pytorch/pull/199779))
- Code cleanups with no behavior change: `c10::irange` loops, unreachable `break`s, unused parameters and constants, and C++23 build fixes ([#201953](https://github.com/pytorch/pytorch/pull/201953), [#201958](https://github.com/pytorch/pytorch/pull/201958), [#202429](https://github.com/pytorch/pytorch/pull/202429), [#201961](https://github.com/pytorch/pytorch/pull/201961), [#199460](https://github.com/pytorch/pytorch/pull/199460), [#203292](https://github.com/pytorch/pytorch/pull/203292), [#204467](https://github.com/pytorch/pytorch/pull/204467))
- Test fixes ([#199922](https://github.com/pytorch/pytorch/pull/199922), [#201373](https://github.com/pytorch/pytorch/pull/201373))
### security
