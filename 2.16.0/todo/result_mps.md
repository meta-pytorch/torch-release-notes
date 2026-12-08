
# Release notes worksheet: mps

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

## mps
### bc breaking
- `masked_scatter` now requires a `bool` mask on MPS and for meta and fake tensors, as on CPU and CUDA ([#201375](https://github.com/pytorch/pytorch/pull/201375))

  A `uint8` mask now raises `RuntimeError: masked_scatter_ only supports boolean masks, but got mask with dtype torch.uint8` on MPS, on meta tensors and when tracing with `torch.compile` or `torch.export`. Use `mask.bool()`.

  Version 2.15:
  ```python
  >>> x.masked_scatter(mask_u8, src).shape  # meta tensors
  torch.Size([4])
  ```

  Version 2.16:
  ```python
  >>> x.masked_scatter(mask_u8.bool(), src).shape
  torch.Size([4])
  ```
  <!-- REVIEW: Meta example ran; MPS half needs a Mac. -->
- `scaled_dot_product_attention` on MPS now reports its Metal kernels as the memory-efficient backend ([#202957](https://github.com/pytorch/pytorch/pull/202957))

  `SDPBackend.MATH` now runs real math, and global backend toggles apply as on CUDA. Higher-order autograd through the default path now raises. Select the Metal kernels with `SDPBackend.EFFICIENT_ATTENTION`; use `MATH` for higher-order gradients.

  Version 2.15:
  ```python
  with sdpa_kernel(SDPBackend.MATH): ...  # Metal kernels
  ```

  Version 2.16:
  ```python
  with sdpa_kernel(SDPBackend.EFFICIENT_ATTENTION): ...  # Metal kernels
  ```
  <!-- REVIEW: Not run (needs macOS). -->
- MPS ops now reject dtypes that CPU and CUDA reject ([#201260](https://github.com/pytorch/pytorch/pull/201260), [#202601](https://github.com/pytorch/pytorch/pull/202601), [#202942](https://github.com/pytorch/pytorch/pull/202942))

  This affects `bool` `threshold`, integer or `bool` `silu`/`huber_loss`/`lerp`/`avg_pool2d_backward`, complex `huber_loss`, and `bool`, `complex32` or unsigned `dot`/`vdot`. They raise `NotImplementedError`. Cast to a float dtype first.

  Version 2.15:
  ```python
  >>> F.silu(torch.ones(3, dtype=torch.int32, device="mps"))
  tensor([0, 0, 0], device='mps:0', dtype=torch.int32)
  ```

  Version 2.16:
  ```python
  >>> F.silu(torch.ones(3, dtype=torch.int32, device="mps"))
  NotImplementedError: "silu_mps" not implemented for 'Int'
  ```
  <!-- REVIEW: Not run (needs a Mac); 2.15 output is a guess. -->
### deprecation
### new features
- Add `torch.linalg.eig`, `torch.linalg.eigvals` and `adaptive_avg_pool3d` on MPS ([#201244](https://github.com/pytorch/pytorch/pull/201244), [#201754](https://github.com/pytorch/pytorch/pull/201754))
- Support MXFP8 and NVFP4 in `scaled_mm` and add `scaled_grouped_mm` on MPS, with `float8_e8m0fnu` and `float4_e2m1fn_x2` dtypes ([#205758](https://github.com/pytorch/pytorch/pull/205758), [#206066](https://github.com/pytorch/pytorch/pull/206066), [#205690](https://github.com/pytorch/pytorch/pull/205690), [#205759](https://github.com/pytorch/pytorch/pull/205759), [#206519](https://github.com/pytorch/pytorch/pull/206519))
### improvements
- Add MPS `legendre_polynomial_p`, `airy_ai` and `segment_reduce` ([#195226](https://github.com/pytorch/pytorch/pull/195226), [#195264](https://github.com/pytorch/pytorch/pull/195264), [#197014](https://github.com/pytorch/pytorch/pull/197014))
- Support fp8 dtypes, Helion kernels and large fused kernels in `torch.compile` on MPS ([#206056](https://github.com/pytorch/pytorch/pull/206056), [#204352](https://github.com/pytorch/pytorch/pull/204352), [#202180](https://github.com/pytorch/pytorch/pull/202180))
- Support uneven adaptive average pooling, 64-bit `linalg.cross` indexing and more deterministic backward ops on MPS ([#201751](https://github.com/pytorch/pytorch/pull/201751), [#203938](https://github.com/pytorch/pytorch/pull/203938), [#197506](https://github.com/pytorch/pytorch/pull/197506))
- Run `nn.LSTM` in lower precision under `torch.autocast("mps")` ([#204653](https://github.com/pytorch/pytorch/pull/204653))
- Add `torch.mps.Stream.query()`, `Stream(device=...)`, `Event` stream arguments and `torch.backends.mps.is_mpp_available()` ([#204528](https://github.com/pytorch/pytorch/pull/204528), [#203622](https://github.com/pytorch/pytorch/pull/203622), [#194111](https://github.com/pytorch/pytorch/pull/194111), [#206525](https://github.com/pytorch/pytorch/pull/206525))
- Add `mps_large_alloc_threshold_mb` to `PYTORCH_ALLOC_CONF` ([#188804](https://github.com/pytorch/pytorch/pull/188804))
- Shrink macOS `libtorch_cpu.dylib` by about 111 MiB ([#197529](https://github.com/pytorch/pytorch/pull/197529))
- Name the overflowing value in MPS range errors ([#201934](https://github.com/pytorch/pytorch/pull/201934))
### bug fixes
- Fix MPS numerics and NaN propagation in complex math, special functions, activations, pooling and `Adam` ([#200736](https://github.com/pytorch/pytorch/pull/200736), [#200900](https://github.com/pytorch/pytorch/pull/200900), [#200902](https://github.com/pytorch/pytorch/pull/200902), [#201093](https://github.com/pytorch/pytorch/pull/201093), [#200267](https://github.com/pytorch/pytorch/pull/200267), [#193394](https://github.com/pytorch/pytorch/pull/193394), [#200929](https://github.com/pytorch/pytorch/pull/200929), [#200928](https://github.com/pytorch/pytorch/pull/200928), [#200952](https://github.com/pytorch/pytorch/pull/200952), [#202897](https://github.com/pytorch/pytorch/pull/202897), [#202904](https://github.com/pytorch/pytorch/pull/202904), [#202381](https://github.com/pytorch/pytorch/pull/202381), [#201756](https://github.com/pytorch/pytorch/pull/201756), [#202890](https://github.com/pytorch/pytorch/pull/202890))
- Fix wrong MPS results in convolutions, pooling, interpolation, `cumsum`, `ctc_loss`, `mv`, `unique_consecutive` and ops on huge tensors ([#193577](https://github.com/pytorch/pytorch/pull/193577), [#206032](https://github.com/pytorch/pytorch/pull/206032), [#206266](https://github.com/pytorch/pytorch/pull/206266), [#201750](https://github.com/pytorch/pytorch/pull/201750), [#202012](https://github.com/pytorch/pytorch/pull/202012), [#202879](https://github.com/pytorch/pytorch/pull/202879), [#203360](https://github.com/pytorch/pytorch/pull/203360), [#202223](https://github.com/pytorch/pytorch/pull/202223), [#202539](https://github.com/pytorch/pytorch/pull/202539), [#202743](https://github.com/pytorch/pytorch/pull/202743), [#203591](https://github.com/pytorch/pytorch/pull/203591), [#203937](https://github.com/pytorch/pytorch/pull/203937))
- Raise clear MPS errors for out-of-memory, invalid BCE inputs and unsupported dtypes ([#200398](https://github.com/pytorch/pytorch/pull/200398), [#201437](https://github.com/pytorch/pytorch/pull/201437), [#201631](https://github.com/pytorch/pytorch/pull/201631), [#205718](https://github.com/pytorch/pytorch/pull/205718), [#191805](https://github.com/pytorch/pytorch/pull/191805), [#206515](https://github.com/pytorch/pytorch/pull/206515))
- Fix MPS copies into unaligned views, a NumPy copy deadlock, and cache key collisions ([#189967](https://github.com/pytorch/pytorch/pull/189967), [#200648](https://github.com/pytorch/pytorch/pull/200648), [#200052](https://github.com/pytorch/pytorch/pull/200052), [#187327](https://github.com/pytorch/pytorch/pull/187327))
- Fix `torch.compile` failures and wrong results on MPS ([#199767](https://github.com/pytorch/pytorch/pull/199767), [#200263](https://github.com/pytorch/pytorch/pull/200263), [#200559](https://github.com/pytorch/pytorch/pull/200559), [#206922](https://github.com/pytorch/pytorch/pull/206922), [#201460](https://github.com/pytorch/pytorch/pull/201460), [#201580](https://github.com/pytorch/pytorch/pull/201580), [#202422](https://github.com/pytorch/pytorch/pull/202422), [#202211](https://github.com/pytorch/pytorch/pull/202211), [#202423](https://github.com/pytorch/pytorch/pull/202423))
- Make MPS available on virtualized Apple GPUs, such as GitHub-hosted macOS runners, which were skipped with the warning `Skipping device ... that does not support Metal 2.0` ([#202928](https://github.com/pytorch/pytorch/pull/202928))
### performance
- Move more MPS ops to native Metal kernels, including SDPA, normalization, `LSTM` and FFTs ([#201745](https://github.com/pytorch/pytorch/pull/201745), [#201765](https://github.com/pytorch/pytorch/pull/201765), [#201411](https://github.com/pytorch/pytorch/pull/201411), [#203392](https://github.com/pytorch/pytorch/pull/203392), [#203984](https://github.com/pytorch/pytorch/pull/203984), [#201361](https://github.com/pytorch/pytorch/pull/201361), [#203032](https://github.com/pytorch/pytorch/pull/203032), [#203033](https://github.com/pytorch/pytorch/pull/203033), [#203457](https://github.com/pytorch/pytorch/pull/203457), [#203458](https://github.com/pytorch/pytorch/pull/203458), [#203459](https://github.com/pytorch/pytorch/pull/203459), [#205399](https://github.com/pytorch/pytorch/pull/205399), [#202745](https://github.com/pytorch/pytorch/pull/202745), [#202746](https://github.com/pytorch/pytorch/pull/202746), [#202943](https://github.com/pytorch/pytorch/pull/202943), [#206683](https://github.com/pytorch/pytorch/pull/206683), [#201724](https://github.com/pytorch/pytorch/pull/201724), [#202121](https://github.com/pytorch/pytorch/pull/202121), [#203015](https://github.com/pytorch/pytorch/pull/203015), [#202930](https://github.com/pytorch/pytorch/pull/202930), [#202742](https://github.com/pytorch/pytorch/pull/202742), [#202662](https://github.com/pytorch/pytorch/pull/202662), [#202663](https://github.com/pytorch/pytorch/pull/202663), [#201310](https://github.com/pytorch/pytorch/pull/201310), [#201998](https://github.com/pytorch/pytorch/pull/201998), [#201999](https://github.com/pytorch/pytorch/pull/201999), [#202000](https://github.com/pytorch/pytorch/pull/202000), [#200791](https://github.com/pytorch/pytorch/pull/200791), [#202301](https://github.com/pytorch/pytorch/pull/202301), [#201351](https://github.com/pytorch/pytorch/pull/201351), [#202302](https://github.com/pytorch/pytorch/pull/202302), [#202541](https://github.com/pytorch/pytorch/pull/202541), [#202311](https://github.com/pytorch/pytorch/pull/202311), [#202542](https://github.com/pytorch/pytorch/pull/202542), [#202312](https://github.com/pytorch/pytorch/pull/202312), [#202630](https://github.com/pytorch/pytorch/pull/202630))
- Speed up MPS SDPA, elementwise, reduction, `bincount` and linalg kernels, and fix slowdowns in upsampling, `Adam` and `softmax` ([#206767](https://github.com/pytorch/pytorch/pull/206767), [#207064](https://github.com/pytorch/pytorch/pull/207064), [#201997](https://github.com/pytorch/pytorch/pull/201997), [#202036](https://github.com/pytorch/pytorch/pull/202036), [#202300](https://github.com/pytorch/pytorch/pull/202300), [#202373](https://github.com/pytorch/pytorch/pull/202373), [#202744](https://github.com/pytorch/pytorch/pull/202744), [#206654](https://github.com/pytorch/pytorch/pull/206654), [#206975](https://github.com/pytorch/pytorch/pull/206975), [#206979](https://github.com/pytorch/pytorch/pull/206979), [#201045](https://github.com/pytorch/pytorch/pull/201045), [#206893](https://github.com/pytorch/pytorch/pull/206893), [#203272](https://github.com/pytorch/pytorch/pull/203272), [#199689](https://github.com/pytorch/pytorch/pull/199689), [#200181](https://github.com/pytorch/pytorch/pull/200181), [#202545](https://github.com/pytorch/pytorch/pull/202545), [#205038](https://github.com/pytorch/pytorch/pull/205038), [#205477](https://github.com/pytorch/pytorch/pull/205477), [#206239](https://github.com/pytorch/pytorch/pull/206239), [#206243](https://github.com/pytorch/pytorch/pull/206243))
### docs
- Document the `torch.mps` stream APIs ([#203652](https://github.com/pytorch/pytorch/pull/203652))
### devs
### not user facing
- MPS test changes: remove tests duplicated by device-generic or OpInfo suites, run more device-generic suites on MPS, fix expected failures, tolerances, memory use and reference cycles ([#200576](https://github.com/pytorch/pytorch/pull/200576), [#200579](https://github.com/pytorch/pytorch/pull/200579), [#202026](https://github.com/pytorch/pytorch/pull/202026), [#202027](https://github.com/pytorch/pytorch/pull/202027), [#202894](https://github.com/pytorch/pytorch/pull/202894), [#201950](https://github.com/pytorch/pytorch/pull/201950), [#201836](https://github.com/pytorch/pytorch/pull/201836), [#201955](https://github.com/pytorch/pytorch/pull/201955), [#202803](https://github.com/pytorch/pytorch/pull/202803))
- Internal MPS refactors: rename `LayerNorm.metal` to `Normalization.metal`, split the linear algebra sources, remove dead SDPA code, share Metal matmul kernels between dense and grouped matmul, share one dense pooling kernel between `max_pool2d` and `avg_pool2d`, use `std::in_range` for range checks, and stop emitting an unused error buffer argument in Inductor-generated Metal kernels ([#201362](https://github.com/pytorch/pytorch/pull/201362), [#201557](https://github.com/pytorch/pytorch/pull/201557), [#201743](https://github.com/pytorch/pytorch/pull/201743), [#203060](https://github.com/pytorch/pytorch/pull/203060), [#203201](https://github.com/pytorch/pytorch/pull/203201), [#206619](https://github.com/pytorch/pytorch/pull/206619), [#203936](https://github.com/pytorch/pytorch/pull/203936), [#202232](https://github.com/pytorch/pytorch/pull/202232))
- Fix the include order in `StorageSharing.cpp` ([#201935](https://github.com/pytorch/pytorch/pull/201935))
- Migrate contained `C10_LIKELY`/`C10_UNLIKELY` uses to C++20 `[[likely]]`/`[[unlikely]]` ([#204081](https://github.com/pytorch/pytorch/pull/204081))
### security
