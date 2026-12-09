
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## cpp_frontend
### bc breaking
- Remove pre-C++20 `c10` shims and unused includes, and move the accumulate-type traits ([#204637](https://github.com/pytorch/pytorch/pull/204637), [#200676](https://github.com/pytorch/pytorch/pull/200676), [#199203](https://github.com/pytorch/pytorch/pull/199203), [#203204](https://github.com/pytorch/pytorch/pull/203204), [#204480](https://github.com/pytorch/pytorch/pull/204480), [#206316](https://github.com/pytorch/pytorch/pull/206316), [#195021](https://github.com/pytorch/pytorch/pull/195021))

  Code using them no longer compiles. Replace `c10::string_view`, `c10::basic_string_view`, `c10::c10_string_view`, `c10::starts_with` and `c10::ends_with` with `std::string_view` and its members. Include `ATen/Context.h` for `at::globalContext()`; `ATen/ops/<op>.h` no longer includes it. Define `__ubsan_ignore_float_divide_by_zero__` yourself; include `c10/util/complex.h` instead of the removed `c10/util/complex_math.h`. Specialize `AccumulateTypeDevice` in `torch::headeronly`, not `at`.

  Version 2.15:
  ```cpp
  #include <ATen/ops/add.h>
  c10::string_view s = "torch";
  auto& ctx = at::globalContext();
  ```

  Version 2.16:
  ```cpp
  // error: 'string_view' is not a member of 'c10'
  // error: 'globalContext' is not a member of 'at'
  #include <ATen/Context.h>
  std::string_view s = "torch";
  ```
- `c10::checked_convert` now throws instead of wrapping negative integers into unsigned types ([#204274](https://github.com/pytorch/pytorch/pull/204274), [#202111](https://github.com/pytorch/pytorch/pull/202111))

  Use the new `c10::unsafe_wrapping_convert` or `static_cast` to keep wrapping. Python scalar conversions are unchanged.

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
- Each `GeneratorImpl` now owns its own canonical Python `torch.Generator` wrapper, and `set_pyobj()` is removed ([#205951](https://github.com/pytorch/pytorch/pull/205951))

  For an undefined input, `THPGenerator_initDefaultGenerator` now returns a new reference to `None` through `THPGenerator_Wrap` instead of creating an empty `Generator` wrapper that points to an undefined C++ `GeneratorImpl`.

  A generator passed through C++ returns to Python as the same object, keeping its subclass and attributes. Calling `set_pyobj()` fails with `error: ... has no member named 'set_pyobj'`; to properly clean up a native Generator, clear the wrapper slot instead.

  Version 2.15:
  ```cpp
  if (self->cdata.defined()) {
    self->cdata.set_pyobj(nullptr);
    self->cdata.~Generator();
  }
  Py_TYPE(_self)->tp_free(_self);
  ```

  Version 2.16:
  ```cpp
  if (self->cdata.defined()) {
  auto* slot = self->cdata.unsafeGetGeneratorImpl()->pyobj_slot();
  if (slot->load_pyobj() == _self) {
    TORCH_INTERNAL_ASSERT(
        self->cdata.getIntrusivePtr().use_count() == 1);
    slot->clear();
  }
  }
  PyObject_ClearWeakRefs(_self);
  self->cdata.~Generator();
  Py_TYPE(_self)->tp_free(_self);
  ```
- `std::numeric_limits<c10::Float8_*>::has_denorm` is now a `std::float_denorm_style`, not a `bool` ([#204209](https://github.com/pytorch/pytorch/pull/204209))

  It prints as `1` instead of `true`, and code expecting a `bool` may not compile. Compare it with `std::denorm_present` on both versions.

  Version 2.15:
  ```cpp
  std::cout << std::boolalpha << L::has_denorm;  // true
  ```

  Version 2.16:
  ```cpp
  std::cout << std::boolalpha << L::has_denorm;  // 1
  std::cout << (L::has_denorm == std::denorm_present);  // true
  ```
- Stable ABI kernels whose schema has `SymInt` must take and return `torch::stable::SymInt` once the extension targets 2.16 ([#205255](https://github.com/pytorch/pytorch/pull/205255))

  `SymInt` values now cross the stable ABI as symbolic integers instead of being materialized to `int64_t`. `TORCH_TARGET_VERSION` defaults to the PyTorch version you build against, so rebuilding unchanged source against 2.16 headers targets 2.16. The signature isn't checked: an `int64_t` kernel still builds, but misreads symbolic values (for example under `torch.compile`) and leaks them. Existing binaries, and builds that set `TORCH_TARGET_VERSION` below 2.16, keep the `int64_t` mapping. To migrate, keep the schema and registration, change the C++ types of `SymInt` arguments and returns to `torch::stable::SymInt`, and call `guard_int` where the kernel needs a concrete integer. `int` schema arguments still map to `int64_t`.

  Version 2.15:
  ```cpp
  // m.def("my_size(SymInt size) -> SymInt")
  int64_t my_size(int64_t size) {
    return existing_integer_impl(size);
  }
  ```

  Version 2.16:
  ```cpp
  torch::stable::SymInt my_size(torch::stable::SymInt size) {
    return torch::stable::SymInt(
        existing_integer_impl(size.guard_int(__FILE__, __LINE__)));
  }
  ```
  <!-- REVIEW: cherry-picked after this worksheet was reviewed (pytorch/pytorch#208512); written from the PR description and not compiled. -->
### deprecation
### new features
- Add stable ABI conversions between C++ values and Python objects, such as layouts, strings and generators ([#205956](https://github.com/pytorch/pytorch/pull/205956), [#205955](https://github.com/pytorch/pytorch/pull/205955), [#205958](https://github.com/pytorch/pytorch/pull/205958), [#205952](https://github.com/pytorch/pytorch/pull/205952), [#205953](https://github.com/pytorch/pytorch/pull/205953), [#205954](https://github.com/pytorch/pytorch/pull/205954), [#205957](https://github.com/pytorch/pytorch/pull/205957))
- Add 15 stable ABI ops, including `mm_out`, `flip`, `masked_select`, `slice`, `empty_strided`, `nonzero` and `roll` ([#197441](https://github.com/pytorch/pytorch/pull/197441), [#205574](https://github.com/pytorch/pytorch/pull/205574), [#205765](https://github.com/pytorch/pytorch/pull/205765), [#197594](https://github.com/pytorch/pytorch/pull/197594), [#198048](https://github.com/pytorch/pytorch/pull/198048), [#198263](https://github.com/pytorch/pytorch/pull/198263))
- Add `Tensor::is_conj()`, `is_neg()`, `is_inference()`, `torch::stable::InferenceMode` and `STABLE_TORCH_WARN(_ONCE)` to the stable ABI ([#203726](https://github.com/pytorch/pytorch/pull/203726), [#205395](https://github.com/pytorch/pytorch/pull/205395), [#200065](https://github.com/pytorch/pytorch/pull/200065))
- Add stable ABI `torch::stable::cpublas` (`brgemm` and others), `cpu::get_cpu_capability` and a CUDA BLAS handle shim ([#204470](https://github.com/pytorch/pytorch/pull/204470), [#206496](https://github.com/pytorch/pytorch/pull/206496), [#206529](https://github.com/pytorch/pytorch/pull/206529))
- Make `TransposeType`, `Math.h`/`zmath.h` functions and `HeaderOnlyArrayRef` printing header-only ([#204244](https://github.com/pytorch/pytorch/pull/204244), [#195038](https://github.com/pytorch/pytorch/pull/195038), [#200425](https://github.com/pytorch/pytorch/pull/200425))
- Add `torch::stable::add` to the stable ABI ([#196762](https://github.com/pytorch/pytorch/pull/196762))
### improvements
- Use the in-process fast symbolizer by default for C++ stack traces, restoring file and line info ([#195800](https://github.com/pytorch/pytorch/pull/195800))
- Support MTIA in stable ABI `DeviceType` conversions ([#205835](https://github.com/pytorch/pytorch/pull/205835))
- Add `C10_LIFETIMEBOUND` and `[[nodiscard]]` to `c10` containers and `weak_intrusive_ptr` to flag dangling references and dropped results ([#201645](https://github.com/pytorch/pytorch/pull/201645), [#201646](https://github.com/pytorch/pytorch/pull/201646), [#201647](https://github.com/pytorch/pytorch/pull/201647), [#201648](https://github.com/pytorch/pytorch/pull/201648), [#190368](https://github.com/pytorch/pytorch/pull/190368))
- Add `torch::stable::call_dispatcher`, which calls an operator by name and passes the extension's `TORCH_TARGET_VERSION` to the dispatcher, so the stable ABI can adapt values to the version the extension targets; prefer it to calling `torch_call_dispatcher` directly ([#205828](https://github.com/pytorch/pytorch/pull/205828))
  <!-- REVIEW: cherry-picked after this worksheet was reviewed (pytorch/pytorch#208471); written from the PR description. -->
### bug fixes
- Fix `cpp_extension.load()` on `.cu` sources on Windows with CUDA 13 ([#188761](https://github.com/pytorch/pytorch/pull/188761))
- Fix link errors for `at::meta::` functions of in-place ops such as `at::meta::relu_` ([#201651](https://github.com/pytorch/pytorch/pull/201651))
### performance
- Skip the dispatcher in stable `zero_`, `copy_`, `clone`, `new_empty` and `new_zeros` ([#202918](https://github.com/pytorch/pytorch/pull/202918))
### docs
- Document `torch::stable::Generator` and the stable ABI's per-call host overhead ([#206512](https://github.com/pytorch/pytorch/pull/206512), [#202438](https://github.com/pytorch/pytorch/pull/202438))
### devs
- Give `torch::headeronly` APIs hidden visibility ([#200126](https://github.com/pytorch/pytorch/pull/200126))
### not user facing
- Mark `c10::safe_conv` `[[nodiscard]]` ([#199779](https://github.com/pytorch/pytorch/pull/199779))
- Code cleanups with no behavior change: `c10::irange` loops, unreachable `break`s, unused parameters and constants, and C++23 build fixes ([#201953](https://github.com/pytorch/pytorch/pull/201953), [#201958](https://github.com/pytorch/pytorch/pull/201958), [#202429](https://github.com/pytorch/pytorch/pull/202429), [#201961](https://github.com/pytorch/pytorch/pull/201961), [#199460](https://github.com/pytorch/pytorch/pull/199460), [#203292](https://github.com/pytorch/pytorch/pull/203292), [#204467](https://github.com/pytorch/pytorch/pull/204467))
- Test fixes ([#199922](https://github.com/pytorch/pytorch/pull/199922), [#201373](https://github.com/pytorch/pytorch/pull/201373))
### security
