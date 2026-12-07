
# Release notes worksheet: python_frontend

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

## python_frontend
### bc breaking
- Selective activation checkpointing (SAC) inside a `saved_tensors_hooks` context now raises an error unless `respect_saved_tensors_hooks` is passed to `torch.utils.checkpoint.checkpoint` ([#200627](https://github.com/pytorch/pytorch/pull/200627))

  Tensors that SAC saves are cached outside the autograd tape, so a surrounding user `saved_tensors_hooks` context (such as `torch.autograd.graph.save_on_cpu`) has never seen them. PyTorch 2.15 added `checkpoint(..., respect_saved_tensors_hooks=None|True|False)` and warned when the argument was left unset in this situation. That `FutureWarning` is now a `RuntimeError`. Code that runs SAC (`create_selective_checkpoint_contexts` or another SAC `context_fn`) inside a `saved_tensors_hooks` or `save_on_cpu` context without passing the argument now fails with `RuntimeError: A saved_tensors_hooks context (e.g. save_on_cpu) is active around a selective activation checkpoint (SAC) region. ...`. Nothing changes when no user hook is active, when the SAC policy saves nothing, for plain (non-selective) checkpointing, or under `torch.compile`.

  Pass `respect_saved_tensors_hooks=False` to keep the old behavior, or `True` to route SAC-saved tensors through your hooks. When a library makes the `checkpoint` call, the library must set the argument. A future release will change the default to respect the hooks (tracked in [#191236](https://github.com/pytorch/pytorch/issues/191236)).

  Version 2.15:
  ```python
  >>> with torch.autograd.graph.save_on_cpu():
  ...     out = checkpoint(f, x, w, use_reentrant=False, context_fn=sac_context_fn)
  FutureWarning: A saved_tensors_hooks context (e.g. save_on_cpu) is active around a selective activation checkpoint region. Tensors that SAC saves currently bypass these hooks, but a future release will route them through the hooks like any other saved tensor. Silence this warning and choose the behavior explicitly by passing respect_saved_tensors_hooks=True|False to torch.utils.checkpoint.checkpoint.
  ```

  Version 2.16:
  ```python
  >>> with torch.autograd.graph.save_on_cpu():
  ...     out = checkpoint(f, x, w, use_reentrant=False, context_fn=sac_context_fn)
  RuntimeError: A saved_tensors_hooks context (e.g. save_on_cpu) is active around a selective activation checkpoint (SAC) region. Tensors that SAC saves have historically bypassed these hooks, but a future release will route them through the hooks like any other saved tensor. Choose the behavior explicitly by passing respect_saved_tensors_hooks=True (route SAC-saved tensors through the hooks) or respect_saved_tensors_hooks=False (keep the legacy behavior) to torch.utils.checkpoint.checkpoint. If the checkpoint call is made by a library, ask its authors to set this argument. See https://github.com/pytorch/pytorch/issues/191236
  >>> with torch.autograd.graph.save_on_cpu():  # keep the 2.15 behavior
  ...     out = checkpoint(f, x, w, use_reentrant=False, context_fn=sac_context_fn,
  ...                      respect_saved_tensors_hooks=False)
  ```
  <!-- REVIEW: labeled python_frontend, but this is an activation checkpointing (autograd) change; check whether it belongs in autograd_frontend. -->
- `repr()` and `str()` of `torch.UntypedStorage` and `torch.TypedStorage` now print only metadata, never the data ([#204532](https://github.com/pytorch/pytorch/pull/204532))

  Before, printing a storage printed every element on its own line, reading each one separately. On CUDA, every element cost a device sync and copy, so printing a 1 GiB storage could take hours. Tools that print locals in tracebacks (such as `pytest --showlocals` or `rich.traceback`) could hang a job this way. Code that parsed the element lines from `str(storage)` or `repr(storage)` now gets only the info line. Use `storage.tolist()`, or view the storage as a tensor, to see the contents.

  Version 2.15:
  ```python
  >>> s = torch.tensor([1, 2, 3, 4], dtype=torch.uint8).untyped_storage()
  >>> print(s)
   1
   2
   3
   4
  [torch.storage.UntypedStorage(device=cpu) of size 4]
  ```

  Version 2.16:
  ```python
  >>> s = torch.tensor([1, 2, 3, 4], dtype=torch.uint8).untyped_storage()
  >>> print(s)
  [torch.storage.UntypedStorage(device=cpu) of size 4]
  >>> s.tolist()
  [1, 2, 3, 4]
  ```
- Conversions from float64 to float16, bfloat16 and the float8 dtypes now round once, so they give the correctly rounded result instead of rounding twice through float32 ([#204075](https://github.com/pytorch/pytorch/pull/204075))

  Previously, converting a float64 value to float16, bfloat16 or a float8 dtype rounded it to float32 first and then to the target dtype. A value just above a rounding midpoint could land exactly on the midpoint in float32 and then tie to even, one ulp away from the correct result. This applies to `Tensor.to`, `copy_`, casts inside operators on CPU and CUDA (including jiterated CUDA kernels), conversions to complex32, Python numbers in `torch.tensor(..., dtype=...)`, and Inductor's CPU kernels. Only results that were rounded incorrectly change, with these exceptions:
  - On CPU, `torch.full` and `fill_` of two or more complex32 elements now raise `RuntimeError: value cannot be converted to type c10::complex<c10::Half> without overflow` for real or imaginary parts beyond 65504, like the other float16 and complex32 fills. They used to return 65504 or inf.
  - `torch.tensor(..., dtype=...)` converts Python integers as doubles, so they now round once, while `torch.full` with the same integer still rounds through float32. The two can now differ for integers beyond float32 precision.
  - The generic vectorized conversion fallback now converts to uint8 the same way as scalar code, so results for negative or out-of-range inputs, which depended on the compiler, can change.

  C++ extensions that call `c10::convert`, `torch::headeronly::convert` or `at::vec::convert` get the new results once they are recompiled. CPU AOTInductor packages built before 2.16 keep the old results until they are rebuilt. To reproduce the old results bit for bit, convert through float32 explicitly, e.g. `x.to(torch.float32).to(torch.float16)`.

  Version 2.15:
  ```python
  >>> x = torch.tensor([1 + 2**-11 + 2**-40], dtype=torch.float64)
  >>> x.to(torch.float16).item()
  1.0
  >>> torch.tensor([2**24 + 2**16 + 1], dtype=torch.bfloat16).item()
  16777216.0
  >>> torch.full((2,), 65510, dtype=torch.complex32)
  tensor([65504.+0.j, 65504.+0.j], dtype=torch.complex32)
  ```

  Version 2.16:
  ```python
  >>> x = torch.tensor([1 + 2**-11 + 2**-40], dtype=torch.float64)
  >>> x.to(torch.float16).item()
  1.0009765625
  >>> x.to(torch.float32).to(torch.float16).item()  # the 2.15 result
  1.0
  >>> torch.tensor([2**24 + 2**16 + 1], dtype=torch.bfloat16).item()
  16908288.0
  >>> torch.full((2,), 65510, dtype=torch.complex32)
  RuntimeError: value cannot be converted to type c10::complex<c10::Half> without overflow
  ```
  <!-- REVIEW: Examples ran on CPU only; the CUDA, jiterator and Inductor CPU vectorized paths are from the PR description. The PR says Inductor's Triton kernels still round twice and a later PR in the stack fixes them; check whether that PR is in 2.16 and merge it into this entry. -->
- Remove NNPACK: `torch.backends.nnpack.is_available()` now returns `False`, `torch._nnpack_spatial_convolution` raises `RuntimeError: _nnpack_spatial_convolution: NNPACK support has been removed from PyTorch`, `torch.backends.nnpack.flags` and `set_flags` have no effect, the `USE_NNPACK` build option and the NNPACK and PeachPy submodules are gone, and convolutions that used NNPACK now use the `Slow2d` (im2col + BLAS) path. NNPACK was unmaintained since 2020, spread a single NaN or Inf input over a whole output tile (#157237), and was about 14x slower than `Slow2d` on Apple Silicon. `AT_NNPACK_ENABLED()` is defined as `0`, so C++ extensions that check it still compile ([#203326](https://github.com/pytorch/pytorch/pull/203326))
  <!-- REVIEW: labels `release notes: python_frontend` and `release notes: export`, nothing export-specific; REVIEW: ran on 2.15 (`is_available()` True, `_nnpack_spatial_convolution` returned a tensor) and 2.16 RC (False, the RuntimeError above), add that as the before/after snippet; `torch.backends.nnpack.flags(enabled=True)` with `conv2d` worked on both -->
### deprecation
### new features
- Honor `interprocess=True` in `torch.Event` and support passing `torch.Event` between processes with `torch.multiprocessing`, so events can be shared across processes on any accelerator ([#193090](https://github.com/pytorch/pytorch/pull/193090), [#193178](https://github.com/pytorch/pytorch/pull/193178))
### improvements
- Accept tensor `low` and `high` bounds, broadcast against the output and differentiable, in the stateless RNG API `torch.func._random.uniform` ([#199790](https://github.com/pytorch/pytorch/pull/199790))
- Support `torch.multinomial` with more than 2**24 categories when sampling without replacement or drawing one sample, and with replacement on CPU and CUDA ([#204153](https://github.com/pytorch/pytorch/pull/204153))
- Explain why each overload rejected a call in "received an invalid combination of arguments" errors ([#202248](https://github.com/pytorch/pytorch/pull/202248))
- Support N-D and broadcast batch dimensions in the `FlopCounterMode` formulas for scaled dot product attention ([#206682](https://github.com/pytorch/pytorch/pull/206682))
- Support complex dtypes in `torch.arange` on CPU and CUDA, which raised `NotImplementedError: "arange_cpu" not implemented for 'ComplexFloat'` ([#194890](https://github.com/pytorch/pytorch/pull/194890))
- Support `torch.Event(..., interprocess=True)` on CUDA by creating the event with `cudaEventInterprocess`; requesting both `enable_timing=True` and `interprocess=True` raises `Cannot create IPC event with timing enabled.` ([#193132](https://github.com/pytorch/pytorch/pull/193132))
- Stop listing `xla` as a valid device type in the error for an unknown device string, since PyTorch/XLA is deprecated in favor of TorchTPU; `torch.device("xla")` still parses ([#201458](https://github.com/pytorch/pytorch/pull/201458))
  <!-- REVIEW: c10/core/Device.cpp; error text checked on 2.15 and 2.16 -->
### bug fixes
- Fix silently wrong `torch.split_with_sizes_copy(..., out=...)` results on CUDA for transposed or channels_last inputs whose layout differs from the outputs ([#203892](https://github.com/pytorch/pytorch/pull/203892))
- Fix `torch.from_file(..., shared=True)` overwriting the first byte of an existing file when growing it ([#204910](https://github.com/pytorch/pytorch/pull/204910))
- Fix biased `torch.multinomial` samples for half and bfloat16 inputs by computing its internals in float ([#204161](https://github.com/pytorch/pytorch/pull/204161))
- Fix inaccurate `torch.special.bessel_j0`, `bessel_j1`, `bessel_y0`, `bessel_y1` and `airy_ai` results (errors up to 3e-6 in float64) ([#201324](https://github.com/pytorch/pytorch/pull/201324))
- Fix `torch.angle` returning 0 instead of π for `-0.0` on CPU, CUDA, MPS and in `torch.compile`, matching NumPy ([#201860](https://github.com/pytorch/pytorch/pull/201860))
  <!-- REVIEW: fixes eager ATen CPU/CUDA/MPS kernels for `torch.angle` (Fixes #78413), Inductor decomposition is a small part; no `release notes:` label; verified on CPU: 2.15 `torch.angle(torch.tensor(-0.0))` gives 0.0, 2.16 gives 3.1416; the owner may treat the numeric change as BC-breaking -->
- Fix `torch.futures.Future.set_exception` so that it marks the underlying C++ future as failed. Previously, the exception was stored as a successful value, so C++ consumers treated the future as having succeeded. Now `torch.futures.collect_all` completes as soon as one future fails. TorchScript `wait` and RPC `async_execution` raise instead of returning the exception object, DDP Python comm hooks surface the original error, and a `Work` created from such a future reports failure. Calling `set_exception` on a completed future still raises, but it no longer corrupts the stored result ([#204279](https://github.com/pytorch/pytorch/pull/204279))
  <!-- REVIEW: These behavior changes match how futures failed from C++ already behave. Decide whether the RPC async_execution and collect_all changes should move to bc breaking. -->
  <!-- REVIEW: labels python_frontend and jit; `torch.futures` is a Python frontend API; `collect_all` and completed-future behavior checked on 2.15.0 and the 2.16.0 RC -->
- Remove the misleading `on CPU` from the dtype errors of `torch.sort` and `torch.topk`, which these checks also raise for tensors on other devices. The messages are now `TypeError: Sort does not support complex dtypes`, `TypeError: topk does not support complex dtypes`, and `NotImplementedError: topk does not support bool dtypes`. In 2.15 they ended in `on CPU`, and the complex ones had a leading space ([#199470](https://github.com/pytorch/pytorch/pull/199470))
  <!-- REVIEW: The 2.15 notes listed the sort complex-dtype error under Complex Frontend; consider complex_frontend instead. -->
- Improve the accuracy of `torch.erfinv` / `torch.special.erfinv` near 1 and -1 on CPU (float64 gains a third Newton-Raphson step) and on MPS, whose kernel had no Newton-Raphson refinement and was accurate to only about 8e-6 relative error ([#201187](https://github.com/pytorch/pytorch/pull/201187))
  <!-- REVIEW: public op accuracy fix; fixes #201178; touches CPU and MPS, so the mps owner may want a mention -->
- Fix `torch._stack` on CPU reading past input storage when the first input is a non-contiguous float or double tensor, such as an expanded tensor ([#201290](https://github.com/pytorch/pytorch/pull/201290))
  <!-- REVIEW: `torch._stack` is private and `torch.stack` (including `out=`) was not affected in testing; check whether this belongs in the notes at all. -->
- Fix `torch.save` crashing with an access violation on Windows ARM64 when a file-like object's `write()` raises; the original exception now propagates ([#197475](https://github.com/pytorch/pytorch/pull/197475))
- Fix the signatures of `Tensor.size`, `Tensor.permute` and `torch.permute` returned by `torch.overrides.get_testing_overrides()` so they match the documentation ([#204277](https://github.com/pytorch/pytorch/pull/204277))
- Fix `torch.gather` returning wrong values, and `scatter_add`/`scatter_reduce` raising `expected scalar type Long but found Int`, on CPU with expanded (stride-0) int32 indices ([#204546](https://github.com/pytorch/pytorch/pull/204546))
- Fix `python -m torch.utils.collect_env` crashing with `KeyError` when xpu-smi 2.x lists GPUs without a `device_name`, and with `UnicodeDecodeError` on localized Windows systems ([#202717](https://github.com/pytorch/pytorch/pull/202717), [#204785](https://github.com/pytorch/pytorch/pull/204785))
- Fix `Tensor.const_data_ptr()` raising `you cannot skip two levels of __torch_function__` on tensor subclasses whose `__torch_function__` redispatches to the wrapped tensor ([#199781](https://github.com/pytorch/pytorch/pull/199781))
### performance
- Parallelize the CPU copy of transposed 2-D tensors (`x.t().contiguous()`, `out.copy_(x.t())`), up to 50x faster with 32 threads ([#200770](https://github.com/pytorch/pytorch/pull/200770))
### docs
- Document the offset shift consistency guarantees of the stateless RNG API ([#205522](https://github.com/pytorch/pytorch/pull/205522))
- Point to the experimental stateless PRNG API in `torch.func._random` from the `torch.manual_seed` and `torch.Generator` docs ([#196020](https://github.com/pytorch/pytorch/pull/196020))
- Nest the `torch.utils` submodule doc pages (`torch.utils.data`, `torch.utils.checkpoint`, `torch.utils.benchmark`, `torch.utils.tensorboard` and others) under `torch.utils` in the docs sidebar; old URLs redirect ([#201404](https://github.com/pytorch/pytorch/pull/201404))
- Add documentation for `torch.clamp_min`, `torch.clamp_max` and the matching `Tensor` methods ([#206846](https://github.com/pytorch/pytorch/pull/206846))
### devs
### not user facing
- Fix and update OpInfo tests and skips for MTIA, ROCm, XPU and FP8 ([#199923](https://github.com/pytorch/pytorch/pull/199923), [#199013](https://github.com/pytorch/pytorch/pull/199013), [#194606](https://github.com/pytorch/pytorch/pull/194606), [#186089](https://github.com/pytorch/pytorch/pull/186089), [#203031](https://github.com/pytorch/pytorch/pull/203031), [#201841](https://github.com/pytorch/pytorch/pull/201841), [#174667](https://github.com/pytorch/pytorch/pull/174667), [#205655](https://github.com/pytorch/pytorch/pull/205655))
- Set `gradcheck_nondet_tol` for the linear interpolate OpInfo ([#199901](https://github.com/pytorch/pytorch/pull/199901))
- Trim `linear_cross_entropy` and `mode` OpInfo sample inputs ([#203278](https://github.com/pytorch/pytorch/pull/203278), [#203277](https://github.com/pytorch/pytorch/pull/203277))
- Fix `sample_kwargs` in the `polygamma` OpInfo ([#174771](https://github.com/pytorch/pytorch/pull/174771))
### security
- Fix an integer overflow in the storage file reader's size computation that a crafted file could use to bypass the size check ([#202236](https://github.com/pytorch/pytorch/pull/202236))
