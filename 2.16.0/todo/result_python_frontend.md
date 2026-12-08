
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## python_frontend
### bc breaking
- `torch.load` with `weights_only=True` now rejects checkpoints in the legacy, non-zipfile format ([#204437](https://github.com/pytorch/pytorch/pull/204437))

  Checkpoints saved before PyTorch 1.6, or with `_use_new_zipfile_serialization=False`, used to load through the restricted unpickler, which is not safe for that format. With `weights_only=True` (the default since 2.6) they now raise `pickle.UnpicklingError`. Load a trusted file once with `weights_only=False` and re-save it with `torch.save`.

  Version 2.15:
  ```python
  >>> torch.load("legacy.pt")
  {'w': tensor([1., 1.])}
  ```

  Version 2.16:
  ```python
  >>> torch.load("legacy.pt")
  _pickle.UnpicklingError: Cannot use ``weights_only=True`` with a checkpoint that is not in the zipfile format, ...
  >>> torch.save(torch.load("legacy.pt", weights_only=False), "legacy.pt")  # trusted files only
  ```
  <!-- REVIEW: cherry-picked after rc2; the 2.16 output is from the diff, not run. Verify on the next RC. -->
- Selective activation checkpointing (SAC) under a `saved_tensors_hooks` context such as `save_on_cpu` now raises unless `torch.utils.checkpoint.checkpoint` gets `respect_saved_tensors_hooks` ([#200627](https://github.com/pytorch/pytorch/pull/200627))

  The 2.15 `FutureWarning` is now `RuntimeError: A saved_tensors_hooks context (e.g. save_on_cpu) is active around a selective activation checkpoint (SAC) region`. Pass `False` for the old behavior or `True` to apply the hooks to SAC-saved tensors.

  Version 2.15:
  ```python
  with torch.autograd.graph.save_on_cpu():
      checkpoint(f, x, use_reentrant=False, context_fn=sac_fn)  # FutureWarning
  ```

  Version 2.16:
  ```python
  with torch.autograd.graph.save_on_cpu():
      checkpoint(f, x, use_reentrant=False, context_fn=sac_fn,
                 respect_saved_tensors_hooks=False)
  ```
- Conversions from float64 to float16, bfloat16 and float8 now round once, correctly, instead of twice through float32 ([#204075](https://github.com/pytorch/pytorch/pull/204075))

  This applies to casts on CPU and CUDA, `torch.tensor(..., dtype=...)` and Inductor CPU kernels, not Inductor's Triton kernels. Only wrongly rounded results change, but CPU `torch.full` of complex32 beyond 65504 now raises `value cannot be converted to type c10::complex<c10::Half> without overflow`. For the old results, convert through float32: `x.float().half()`.

  Version 2.15:
  ```python
  >>> torch.tensor(1 + 2**-11 + 2**-40, dtype=torch.float64).half().item()
  1.0
  ```

  Version 2.16:
  ```python
  >>> torch.tensor(1 + 2**-11 + 2**-40, dtype=torch.float64).half().item()
  1.0009765625
  ```
- Remove NNPACK; convolutions that used it now take the im2col + BLAS path ([#203326](https://github.com/pytorch/pytorch/pull/203326))

  NNPACK was unmaintained, slow, and spread NaNs across output tiles. `torch.backends.nnpack.flags` does nothing, `USE_NNPACK` is gone, and `torch._nnpack_spatial_convolution` raises `NNPACK support has been removed from PyTorch`; use `F.conv2d`.

  Version 2.15:
  ```python
  >>> torch.backends.nnpack.is_available()
  True
  ```

  Version 2.16:
  ```python
  >>> torch.backends.nnpack.is_available()
  False
  ```
- `str()` and `repr()` of `torch.UntypedStorage` and `torch.TypedStorage` now print only metadata, not the elements ([#204532](https://github.com/pytorch/pytorch/pull/204532))

  Printing a large storage, especially on CUDA, could take hours. Use `storage.tolist()` for the contents.

  Version 2.15:
  ```python
  >>> torch.tensor([7], dtype=torch.uint8).untyped_storage()
   7
  [torch.storage.UntypedStorage(device=cpu) of size 1]
  ```

  Version 2.16:
  ```python
  >>> torch.tensor([7], dtype=torch.uint8).untyped_storage()
  [torch.storage.UntypedStorage(device=cpu) of size 1]
  ```
- `torch.angle` of a real `-0.0` now returns π instead of 0, matching NumPy ([#201860](https://github.com/pytorch/pytorch/pull/201860))

  To keep the old result, add `0.0` first, which turns `-0.0` into `0.0`.

  Version 2.15:
  ```python
  >>> torch.angle(torch.tensor([-0.0]))
  tensor([0.])
  ```

  Version 2.16:
  ```python
  >>> torch.angle(torch.tensor([-0.0]))
  tensor([3.1416])
  >>> torch.angle(torch.tensor([-0.0]) + 0.0)
  tensor([0.])
  ```
### deprecation
### new features
- Support `torch.Event(..., interprocess=True)`, including on CUDA, and passing events between processes with `torch.multiprocessing` ([#193090](https://github.com/pytorch/pytorch/pull/193090), [#193178](https://github.com/pytorch/pytorch/pull/193178), [#193132](https://github.com/pytorch/pytorch/pull/193132))
### improvements
- Support complex dtypes in `torch.arange` ([#194890](https://github.com/pytorch/pytorch/pull/194890))
- Explain why each overload rejected the call in "invalid combination of arguments" errors, and stop listing `xla` in unknown-device errors ([#202248](https://github.com/pytorch/pytorch/pull/202248), [#201458](https://github.com/pytorch/pytorch/pull/201458))
- Accept tensor `low` and `high` in the experimental stateless RNG `torch.func._random.uniform` ([#199790](https://github.com/pytorch/pytorch/pull/199790))
- Support N-D and broadcast batch dimensions in `FlopCounterMode`'s SDPA formulas ([#206682](https://github.com/pytorch/pytorch/pull/206682))
### bug fixes
- Fix biased `torch.multinomial` samples for float16 and bfloat16, and support more than 2**24 categories ([#204161](https://github.com/pytorch/pytorch/pull/204161), [#204153](https://github.com/pytorch/pytorch/pull/204153))
- Fix wrong results from CPU `torch.gather` with expanded int32 indices and from CUDA `torch.split_with_sizes_copy(..., out=...)` with transposed inputs ([#204546](https://github.com/pytorch/pytorch/pull/204546), [#203892](https://github.com/pytorch/pytorch/pull/203892))
- Fix `Future.set_exception` storing the exception as a value; `torch.futures.collect_all`, `wait` and RPC now see the failure ([#204279](https://github.com/pytorch/pytorch/pull/204279))
- Improve the accuracy of `torch.special` Bessel and Airy functions and of `torch.erfinv` ([#201324](https://github.com/pytorch/pytorch/pull/201324), [#201187](https://github.com/pytorch/pytorch/pull/201187))
- Fix `torch.from_file(..., shared=True)` overwriting a file's first byte, and `torch.save` crashing on Windows ARM64 when `write()` raises ([#204910](https://github.com/pytorch/pytorch/pull/204910), [#197475](https://github.com/pytorch/pytorch/pull/197475))
- Fix `Tensor.const_data_ptr()` on redispatching tensor subclasses, and the `Tensor.size` and `permute` signatures in `torch.overrides.get_testing_overrides()` ([#199781](https://github.com/pytorch/pytorch/pull/199781), [#204277](https://github.com/pytorch/pytorch/pull/204277))
- Fix `torch.utils.collect_env` crashes with xpu-smi 2.x and on localized Windows ([#202717](https://github.com/pytorch/pytorch/pull/202717), [#204785](https://github.com/pytorch/pytorch/pull/204785))
- Drop the misleading "on CPU" from `torch.sort` and `torch.topk` dtype errors ([#199470](https://github.com/pytorch/pytorch/pull/199470))
- Fix `torch.segment_reduce` losing precision for float16 and bfloat16 inputs on CPU and CUDA by accumulating in float ([#204079](https://github.com/pytorch/pytorch/pull/204079))
### performance
- Parallelize CPU copies of transposed 2-D tensors, up to 50x faster ([#200770](https://github.com/pytorch/pytorch/pull/200770))
### docs
- Document the experimental stateless RNG `torch.func._random` and link it from `torch.manual_seed` ([#205522](https://github.com/pytorch/pytorch/pull/205522), [#196020](https://github.com/pytorch/pytorch/pull/196020))
- Nest the `torch.utils` submodule pages under `torch.utils` in the docs ([#201404](https://github.com/pytorch/pytorch/pull/201404))
- Document `torch.clamp_min` and `torch.clamp_max` ([#206846](https://github.com/pytorch/pytorch/pull/206846))
### devs
### not user facing
- Fix and update OpInfo tests and skips for MTIA, ROCm, XPU and FP8 ([#199923](https://github.com/pytorch/pytorch/pull/199923), [#199013](https://github.com/pytorch/pytorch/pull/199013), [#194606](https://github.com/pytorch/pytorch/pull/194606), [#186089](https://github.com/pytorch/pytorch/pull/186089), [#203031](https://github.com/pytorch/pytorch/pull/203031), [#201841](https://github.com/pytorch/pytorch/pull/201841), [#174667](https://github.com/pytorch/pytorch/pull/174667), [#205655](https://github.com/pytorch/pytorch/pull/205655))
- Set `gradcheck_nondet_tol` for the linear interpolate OpInfo ([#199901](https://github.com/pytorch/pytorch/pull/199901))
- Trim `linear_cross_entropy` and `mode` OpInfo sample inputs ([#203278](https://github.com/pytorch/pytorch/pull/203278), [#203277](https://github.com/pytorch/pytorch/pull/203277))
- Fix `sample_kwargs` in the `polygamma` OpInfo ([#174771](https://github.com/pytorch/pytorch/pull/174771))
- Fix the private `torch._stack` reading past input storage on CPU for non-contiguous float inputs; `torch.stack` is unaffected ([#201290](https://github.com/pytorch/pytorch/pull/201290))
### security
- Fix an integer overflow that let a crafted file bypass the storage file reader's size check ([#202236](https://github.com/pytorch/pytorch/pull/202236))
- Block the `traceback` and `linecache` modules in the `weights_only` unpickler, closing an arbitrary file read through `torch.load(weights_only=True)`; allowlist entries from blocklisted modules are now ignored ([#200797](https://github.com/pytorch/pytorch/pull/200797))
