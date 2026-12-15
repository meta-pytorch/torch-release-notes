# PyTorch 2.16.0 Release Notes

- [Highlights](#highlights)
- [Backwards Incompatible Changes](#backwards-incompatible-changes)
- [Deprecations](#deprecations)
- [New Features](#new-features)
- [Improvements](#improvements)
- [Bug fixes](#bug-fixes)
- [Performance](#performance)
- [Security](#security)
- [Developers](#developers)

# Highlights

> **AI-generated proposal.** Drafted from this release's New Features and BC-breaking entries and a pre-cut release blog draft; replace it with the release blog's highlights before publishing.

- **Deprecated TorchScript frontend APIs are removed:** `torch.jit.script`, `trace`, `load`, `save`, `freeze` and related APIs, and `torch.load` of TorchScript archives, now raise errors; migrate to `torch.export`, `torch.compile` or ExecuTorch, as appropriate ([#203621](https://github.com/pytorch/pytorch/pull/203621))
- **`torch.compiler.precompile` captures whole programs:** `DynamoTracer` is the default, so a capture can span graph breaks, shape-dependent branches and multiple calls, and serving can run with no compilation at all ([#198138](https://github.com/pytorch/pytorch/pull/198138), [#198217](https://github.com/pytorch/pytorch/pull/198217), [#198953](https://github.com/pytorch/pytorch/pull/198953))
- **C++ FakeTensor (opt-in)** speeds up the FakeTensor work behind `torch.compile` and `torch.export` by about 22x per operator and reduces compile time by up to 30%; set `torch._dynamo.config.use_cpp_fake_tensor = True` or `CPP_FAKETENSOR=1`, with no code changes ([#203092](https://github.com/pytorch/pytorch/pull/203092), [#203853](https://github.com/pytorch/pytorch/pull/203853), [#204979](https://github.com/pytorch/pytorch/pull/204979), [#205160](https://github.com/pytorch/pytorch/pull/205160))
- **Public functional collectives** in `torch.distributed.functional_collectives`, with autograd support and per-collective NCCL configuration; `torch.distributed.nn.functional` is deprecated ([#200479](https://github.com/pytorch/pytorch/pull/200479), [#194826](https://github.com/pytorch/pytorch/pull/194826), [#200480](https://github.com/pytorch/pytorch/pull/200480))
- **Encrypted distributed traffic:** TCPStore rendezvous can use TLS with certificates or TLS 1.3 pre-shared keys, and NCCL TCP sockets can be encrypted with a pre-shared key ([#204159](https://github.com/pytorch/pytorch/pull/204159), [#204294](https://github.com/pytorch/pytorch/pull/204294), [#204291](https://github.com/pytorch/pytorch/pull/204291))
- **Process group backends written in Python** through the new public `dist.BackendBase`, and one-sided transports gain a Mooncake backend and multi-peer endpoints ([#200689](https://github.com/pytorch/pytorch/pull/200689), [#202780](https://github.com/pytorch/pytorch/pull/202780), [#202536](https://github.com/pytorch/pytorch/pull/202536))
- **CUDA graphs for AOTInductor models**, checked at compile time and run through `run_with_lazy_cuda_graphs`, plus AOTInductor, CUDA graph tree and FlexAttention support for out-of-tree accelerators ([#202229](https://github.com/pytorch/pytorch/pull/202229), [#202231](https://github.com/pytorch/pytorch/pull/202231), [#204396](https://github.com/pytorch/pytorch/pull/204396), [#194598](https://github.com/pytorch/pytorch/pull/194598))
- **Faster Apple Silicon** as attention, LSTM, FFT and normalization move to native Metal kernels ([#201745](https://github.com/pytorch/pytorch/pull/201745), [#201411](https://github.com/pytorch/pytorch/pull/201411))
- **Broader platform support:** CUDA 13.5 wheels alongside the default CUDA 13.2, ROCm 10.1 and 10.2 wheels, Windows CUDA wheels that use NVIDIA's PyPI runtime packages, and faster FSDP2 sharding on non-zero dimensions ([#204391](https://github.com/pytorch/pytorch/pull/204391), [#196753](https://github.com/pytorch/pytorch/pull/196753), [#194056](https://github.com/pytorch/pytorch/pull/194056), [#197204](https://github.com/pytorch/pytorch/pull/197204))

For more details about these highlighted features, you can look at the release blogpost. Below are the full release notes for this release. Backwards incompatible changes, deprecations and new features link up to three of their pull requests; every pull request in the release is listed by area in the [release notes worksheets](https://github.com/meta-pytorch/torch-release-notes/tree/main/2.16.0).

# Backwards Incompatible Changes

## JIT

### Remove the deprecated `torch.jit` frontend APIs `script`, `script_method`, `interface`, `trace`, `trace_module`, `load`, `save`, `freeze`, `optimize_for_inference`, `set_fusion_strategy`, `fork` and `wait`, and TorchScript loading in `torch.load` ([#203621](https://github.com/pytorch/pytorch/pull/203621))

Calling them raises `AttributeError: module 'torch.jit' has no attribute '<name>'`. `torch.load` raises the `RuntimeError` below for every TorchScript archive, including those from C++ `torch::save`; tensor and `state_dict` checkpoints still load. `ScriptModule`, `CompilationUnit`, `ignore`, `unused`, `is_scripting`, `is_tracing` and C++ `torch::jit::load` remain. Move each use to its replacement, as appropriate: `torch.compile` to speed up a model in Python, `torch.export` to capture a model and save it for deployment, and ExecuTorch for mobile and edge devices. Pass C++ tensors to Python with `torch::pickle_save`, or load old archives with PyTorch 2.15.

Version 2.15:
```python
>>> torch.jit.save(torch.jit.script(MyModule()), "m.pt")  # FutureWarning
>>> torch.load("m.pt", weights_only=False)
RecursiveScriptModule(original_name=MyModule)
```

Version 2.16:
```python
>>> torch.jit.script(MyModule())
AttributeError: module 'torch.jit' has no attribute 'script'
>>> torch.load("m.pt", weights_only=False)
RuntimeError: TorchScript archives are no longer supported by torch.load. ...
>>> torch.export.save(torch.export.export(MyModule(), (torch.ones(2),)), "m.pt2")
```
<!-- REVIEW: Highlights candidate? -->

## Python Frontend

### `torch.load` with `weights_only=True` now rejects checkpoints in the legacy, non-zipfile format ([#204437](https://github.com/pytorch/pytorch/pull/204437))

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

### Conversions from float64 to float16, bfloat16 and float8 now round once, correctly, instead of twice through float32 ([#204075](https://github.com/pytorch/pytorch/pull/204075))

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

### Remove NNPACK; convolutions that used it now take the im2col + BLAS path ([#203326](https://github.com/pytorch/pytorch/pull/203326))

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

### `str()` and `repr()` of `torch.UntypedStorage` and `torch.TypedStorage` now print only metadata, not the elements ([#204532](https://github.com/pytorch/pytorch/pull/204532))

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

### `torch.angle` of a real `-0.0` now returns π instead of 0, matching NumPy ([#201860](https://github.com/pytorch/pytorch/pull/201860))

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

## Dataloader Frontend

### Remove the deprecated `RoutedDecoder` datapipe, `.routed_decode()` and `torch.utils.data.datapipes.utils.decoder` ([#204066](https://github.com/pytorch/pytorch/pull/204066))

They had warned since 1.12, and their default handlers unpickled untrusted data. There is no replacement; decode samples in your own function.

Version 2.15:
```python
dp = IterableWrapper(pairs).routed_decode()  # FutureWarning
```

Version 2.16:
```python
dp = IterableWrapper(pairs).routed_decode()  # AttributeError
dp = IterableWrapper(pairs).map(my_decode_fn)
```

## torch.nn

### `varlen_attn` now returns a differentiable lse with `return_aux=AuxRequest(lse=True)` ([#206399](https://github.com/pytorch/pytorch/pull/206399))

Its gradient was silently dropped, giving wrong `q` and `k` gradients. On FA2 or cuDNN, backward now raises `NotImplementedError: Backpropagating through the lse returned by varlen_attn requires the FA4 ...`. Call `activate_flash_attention_impl("FA4")`, or detach an unused lse (required under `torch.compile` and reentrant checkpointing).

Version 2.15:
```python
(out.sum() + aux.lse.sum()).backward()  # lse gradient dropped
```

Version 2.16:
```python
(out.sum() + aux.lse.sum()).backward()  # correct on FA4, error otherwise
lse = aux.lse.detach()  # unused lse
```
<!-- REVIEW: needs CUDA; not run. -->

### `adaptive_avg_pool2d` raises `ValueError` instead of `RuntimeError` for invalid input or `output_size` ([#195550](https://github.com/pytorch/pytorch/pull/195550))

`except RuntimeError:` no longer catches them.

Version 2.15:
```python
F.adaptive_avg_pool2d(x, (-1, 2))
# RuntimeError: adaptive_avg_pool2d: elements of output_size must be greater than or equal to 0 ...
```

Version 2.16:
```python
F.adaptive_avg_pool2d(x, (-1, 2))
# ValueError: (same message)
```

## Optimizer

### Optimizers and learning rate schedulers now raise `ValueError` for out-of-range hyperparameters ([#206075](https://github.com/pytorch/pytorch/pull/206075), [#206070](https://github.com/pytorch/pytorch/pull/206070), [#199953](https://github.com/pytorch/pytorch/pull/199953))

This covers a non-integer or non-positive `StepLR` `step_size`, `ConstantLR` `factor` outside `[0, 1]`, NaN `LinearLR` factors or EMA `decay`, `RMSprop` `alpha` or `SGD` `dampening` outside `[0, 1]`, unordered `Rprop` `step_sizes`, and NaN `SGD` `lr`, `momentum` or `weight_decay`. Pass values in the documented ranges.

Version 2.15:
```python
StepLR(opt, step_size=2.0)  # accepted
```

Version 2.16:
```python
StepLR(opt, step_size=2.0)
# ValueError: Expected positive integer step_size, but got 2.0
StepLR(opt, step_size=2)
```

## Autograd

### Selective activation checkpointing (SAC) under a `saved_tensors_hooks` context such as `save_on_cpu` now raises unless `torch.utils.checkpoint.checkpoint` passes `respect_saved_tensors_hooks` explicitly ([#200627](https://github.com/pytorch/pytorch/pull/200627))

When a `saved_tensors_hooks` context (e.g. `save_on_cpu`) is active around a selective activation checkpoint (SAC) region, in 2.15, those hooks only apply to the inputs of the AC region and do not apply to the tensors saved by SAC. In 2.16 you must either pass `False` if you'd like to preserve the old behavior or `True` to apply the hooks to SAC-saved tensors.

Version 2.15:
```python
with torch.autograd.graph.save_on_cpu():
    checkpoint(f, x, use_reentrant=False, context_fn=sac_fn)  # FutureWarning
```

Version 2.16 (to preserve existing behavior):
```python
with torch.autograd.graph.save_on_cpu():
    checkpoint(f, x, use_reentrant=False, context_fn=sac_fn,
               respect_saved_tensors_hooks=False)
```

Version 2.16 (if you want the ambient saved tensor hooks to be applied to the SAC-saved tensors):
```python
with torch.autograd.graph.save_on_cpu():
    checkpoint(f, x, use_reentrant=False, context_fn=sac_fn,
               respect_saved_tensors_hooks=True)
```

## Distributed

### `torch.ops.symm_mem.fused_all_gather_scaled_matmul` and `fused_scaled_matmul_reduce_scatter` now take a scaling type and swizzle type after each scale, and drop `result_scales`/`result_scale` ([#205965](https://github.com/pytorch/pytorch/pull/205965), [#205967](https://github.com/pytorch/pytorch/pull/205967))

This lets them express block scaling such as MXFP8. Old-style calls fail with `Expected a value of type 'int' for argument 'scaling_type_a'`; pass `torch.nn.functional.ScalingType`/`SwizzleType` values. Async-TP fusion in `torch.compile` now leaves unsupported `_scaled_mm` calls unfused.

Version 2.15:
```python
fused_all_gather_scaled_matmul(A, [B], A_scale, [B_scale], dim, group, biases, result_scales, out_dtypes, use_fast_accum)
```

Version 2.16:
```python
tw, ns = ScalingType.TensorWise.value, SwizzleType.NO_SWIZZLE.value
fused_all_gather_scaled_matmul(A, [B], A_scale, tw, ns, [B_scale], tw, ns, dim, group, biases, out_dtypes, use_fast_accum)
```

## Distributed (c10d)

### Remove the legacy NCCL backend: `nccl-legacy` is gone and `TORCH_DIST_USE_NCCL2=0` has no effect ([#205374](https://github.com/pytorch/pytorch/pull/205374))

The 2.15 notes announced this removal. `nccl` and `nccl-lazy` always use the new implementation, and `init_process_group("nccl-legacy")` fails with `AssertionError: Unknown backend type nccl-legacy`. `dist.ProcessGroupNCCL` is now the new class, so legacy-only methods such as `comm_split_count()` are gone and the `ProcessGroupNCCL(store, rank, size, timeout=...)` constructor is removed; set `Options._timeout` instead. C++ extensions must include `c10d/nccl2/ProcessGroupNCCL.hpp`.

Version 2.15:
```python
dist.init_process_group("nccl-legacy")
```

Version 2.16:
```python
dist.init_process_group("nccl", device_id=torch.device("cuda", local_rank))
```

### Remove the legacy `TCPStore` backend; `use_libuv=False` is ignored and deprecated ([#204261](https://github.com/pytorch/pytorch/pull/204261))

libuv, the default since 2.4, is the only backend. `use_libuv=False`, `?use_libuv=0` and `USE_LIBUV=0` emit a `FutureWarning`, and `libuvBackend` is always `True`. Code that forced the legacy backend now hits libuv's limits (8 KiB keys, 8 MiB values): an oversized `set` can appear to succeed, then the next read raises `DistNetworkError`. Remove the option and keep large payloads out of the store.

Version 2.15:
```python
>>> s = dist.TCPStore("127.0.0.1", 0, 1, True, use_libuv=False)
>>> s.set("k" * 9000, "v"); s.get("k" * 9000)
b'v'
```

Version 2.16:
```python
>>> s = dist.TCPStore("127.0.0.1", 0, 1, True, use_libuv=False)
FutureWarning: TCPStore use_libuv=False (USE_LIBUV=0, ?use_libuv=0) is deprecated and ignored since PyTorch 2.16: libuv is the only backend. Remove the option to silence this warning.
>>> s.set("k" * 9000, "v"); s.get("k" * 9000)
torch.distributed.DistNetworkError: Connection reset by peer
```

### Remove `torch.distributed.config.use_torchcomms` and `TORCH_DISTRIBUTED_USE_TORCHCOMMS` ([#205741](https://github.com/pytorch/pytorch/pull/205741))

Communicator libraries such as TorchComms now register through the `torch.distributed.backends` entry point group; select them by backend name. The environment variable is ignored, and `split_group` now rejects `encryption_psk` on non-NCCL parents instead of dropping it.

Version 2.15:
```python
>>> torch.distributed.config.use_torchcomms = True
```

Version 2.16:
```python
>>> torch.distributed.config.use_torchcomms = True
AttributeError: torch.distributed.config.use_torchcomms does not exist
>>> dist.init_process_group("<backend name the library registers>")
```

### Remove process group completion hooks ([#203328](https://github.com/pytorch/pytorch/pull/203328))

`ProcessGroup.supports_completion_hooks` and `Backend.supports_completion_hooks` (new in 2.15) and the C++ completion-hook API are removed; Flight Recorder now uses each collective's result future. Out-of-tree backends must drop those overrides and, to keep `duration_ms` in Flight Recorder, override `Work::hasFutureResult()` and `Backend::collectivesTimingEnabled()`. With `nccl`, work still queued at shutdown or `reconfigure()` now ends as timed out or failed, so its `wait()` can raise `DistBackendError`.

Version 2.15:
```python
>>> dist.group.WORLD.supports_completion_hooks
False
```

Version 2.16:
```python
>>> dist.group.WORLD.supports_completion_hooks
AttributeError: 'torch._C._distributed_c10d.ProcessGroup' object has no attribute 'supports_completion_hooks'
```

### Replace `new_transport_rank` in the experimental `torch.distributed._transport` API with `Transport.connect_rank` ([#202670](https://github.com/pytorch/pytorch/pull/202670))

`connect_rank` connects one transport to many peers through a Store. Importing the old function raises `ImportError: cannot import name 'new_transport_rank'`. A failed `connect_rank` no longer closes the transport.

Version 2.15:
```python
t = new_transport_rank(backend, device, store=store, peer_rank=p, rank=r, bootstrap_timeout=30.0)
```

Version 2.16:
```python
t = new_transport(backend, device)
t.connect_rank(p, store=store, rank=r, tag=backend.lower(), timeout=30.0)
```

## Distributed Sharded

### `ShardedGradScaler` now defaults to the current accelerator instead of CUDA ([#200621](https://github.com/pytorch/pytorch/pull/200621))

On XPU, HPU, MTIA or PrivateUse1, `ShardedGradScaler()` used to warn `torch.cuda.amp.GradScaler is enabled, but CUDA is not available.  Disabling.` and skip loss scaling; now it is enabled. For CPU training on an accelerator host, pass `device="cpu"`. For the old behavior, pass `device="cuda"`.

Version 2.15:
```python
>>> ShardedGradScaler().is_enabled()  # on XPU
False
```

Version 2.16:
```python
>>> ShardedGradScaler().is_enabled()  # on XPU
True
```
<!-- REVIEW: run with the accelerator mocked as XPU on CPU; confirm on XPU. -->

## Linear Algebra Frontend

### CPU `torch.linalg.vector_norm` with `ord` 0, 1 and 2 now uses cascade summation, which also changes `torch.nansum` and `torch.nanmean` ([#202533](https://github.com/pytorch/pytorch/pull/202533))

Large norms are more accurate and up to 40x faster, but CPU norms and `nansum` can differ from 2.15 in the last bits and depend on the thread count. A multi-threaded `nansum` over `inf` and `-inf` now returns NaN, as `np.nansum` does. The old order cannot be restored; compare results with a tolerance.

Version 2.15:
```python
>>> x = torch.ones(2**16); x[0], x[1] = float("inf"), float("-inf")
>>> torch.nansum(x)  # 4 threads
tensor(32768.)
```

Version 2.16:
```python
>>> torch.nansum(x)  # 4 threads
tensor(nan)
```

### `torch.linalg.svd` and `torch.linalg.svdvals` now validate `driver=` on every device and for empty inputs, and ignore it with a warning on ROCm ([#198465](https://github.com/pytorch/pytorch/pull/198465))

Unknown names now raise `unknown svd driver <name>. Expected one of gesvd, gesvdj, or gesvda.`, and empty inputs off cuSOLVER raise ``keyword argument `driver=` is only supported on CUDA inputs with cuSOLVER backend`` too. On ROCm, valid names now warn and keep the `gesvd` fallback. Pass `driver=` only on CUDA with cuSOLVER.

Version 2.15:
```python
>>> torch.linalg.svd(torch.randn(3, 3), driver="foo")
RuntimeError: torch.linalg.svd: keyword argument `driver=` is only supported on CUDA inputs with cuSOLVER backend.
```

Version 2.16:
```python
>>> torch.linalg.svd(torch.randn(3, 3), driver="foo")
RuntimeError: torch.linalg.svd: unknown svd driver foo. Expected one of gesvd, gesvdj, or gesvda.
```

### On CUDA, `torch.linalg.lu_factor(..., pivot=False)` and `torch.linalg.ldl_factor(..., hermitian=True)` no longer use MAGMA, even with `torch.backends.cuda.preferred_linalg_library("magma")` ([#195439](https://github.com/pytorch/pytorch/pull/195439), [#201844](https://github.com/pytorch/pytorch/pull/201844), [#201048](https://github.com/pytorch/pytorch/pull/201048))

This completes the move away from MAGMA that 2.15 started with pivoted LU. It affects only code that sets `torch.backends.cuda.preferred_linalg_library("magma")`: both ops now use faster cuSOLVER or built-in kernels, and `lu_factor` warns `MAGMA, as a linear algebra backend, is deprecated`. Use the default backend.

Version 2.15:
```python
torch.backends.cuda.preferred_linalg_library("magma")
torch.linalg.lu_factor(A, pivot=False)  # MAGMA
```

Version 2.16:
```python
torch.backends.cuda.preferred_linalg_library("default")
torch.linalg.lu_factor(A, pivot=False)  # cuSOLVER
```
<!-- REVIEW: not run (needs CUDA with MAGMA); on ROCm ldl_factor still uses MAGMA and its warning names linalg.eig -->

## Profiler

### Each profiler session now decides for itself whether to trace the GPU ([#202625](https://github.com/pytorch/pytorch/pull/202625))

In 2.15 the first session in a process decided for every later one. After a CPU-only first session, later sessions that asked for `ProfilerActivity.CUDA` recorded no GPU events. After a CUDA session, later CPU-only sessions still recorded CUDA runtime events such as `cudaLaunchKernel`. Each session now records only the activities it asks for. CPU-only sessions never record device runtime or driver events (CUDA, HIP or XPU), so filters such as `{ProfilerActivity.CPU: ["CUDA_RUNTIME"]}` return nothing; request them under the device activity instead, as in `{ProfilerActivity.CUDA: ["CUDA_RUNTIME"]}`. `toggle_collection_dynamic(True, [ProfilerActivity.CUDA])` on a stopped profiler no longer turns on GPU tracing for later sessions, and toggling `ProfilerActivity.CPU` on in a session that doesn't collect CPU now warns instead of crashing.

Version 2.15:
```python
with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]):
    model(x)
with profile(activities=[ProfilerActivity.CPU]) as prof:
    model(x)  # prof.events() includes cudaLaunchKernel
```

Version 2.16:
```python
with profile(activities=[ProfilerActivity.CPU]) as prof:
    model(x)  # no CUDA runtime events, even after a CUDA session
with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: ["CUDA_RUNTIME"]}]) as prof:
    model(x)  # cudaLaunchKernel, no GPU kernels
```

### `export_chrome_trace` now raises when it cannot write, and keeps the trace for a retry ([#203080](https://github.com/pytorch/pytorch/pull/203080))

Previously a failed export only logged `Failed to open '...'`, and a retry raised `RuntimeError: Trace is already saved.` It now raises `RuntimeError: Failed to save trace to '<path>': <reason>`, and a later export to a writable path succeeds. Compressed exports still raise `OSError`, but no longer consume the trace. Create the directory first or catch the error.

Version 2.15:
```python
>>> prof.export_chrome_trace("/nonexistent_dir/trace.json")  # logs an error and returns
>>> prof.export_chrome_trace("trace.json")
RuntimeError: Trace is already saved.
```

Version 2.16:
```python
>>> prof.export_chrome_trace("/nonexistent_dir/trace.json")
RuntimeError: Failed to save trace to '/nonexistent_dir/trace.json': No such file or directory
>>> prof.export_chrome_trace("trace.json")  # writes the trace
```

### Cuspy (`torch.profiler.CuspyConfig`) now requires a PyTorch build with CUDA 13.5 or newer and libcupti 13.5 or newer ([#203609](https://github.com/pytorch/pytorch/pull/203609))

In 2.15 Cuspy checked only for libcupti 13.3+, which a newer `cupti-python` wheel could satisfy on CUDA 13.2 builds, where Cuspy could hang. On the default CUDA 13.2 and the CUDA 13.4 wheels, Cuspy now stays off and logs `Cuspy observer unavailable: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2` when the profile starts; an older libcupti logs `Cuspy requires libcupti >= 130500; ...`. The profile still runs, but `export_chrome_trace` warns `Cuspy observer unavailable; skipping chrome trace export` and writes no file. Install the CUDA 13.5 wheels to keep using Cuspy.

Version 2.15 (CUDA 13.2 wheel with `cupti-python` 13.5):
```python
>>> from torch.profiler import profile, ProfilerActivity, ProfilerActivityConfig, CuspyConfig
>>> cfg = ProfilerActivityConfig(profiler_configs=[CuspyConfig()])
>>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cfg}]) as prof:
...     torch.ones(1024, device="cuda").sum()
# Cuspy starts
```

Version 2.16 (same setup):
```python
>>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cfg}]) as prof:
...     torch.ones(1024, device="cuda").sum()
W... Cuspy observer unavailable: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2
>>> prof.export_chrome_trace("trace.json")
UserWarning: Cuspy observer unavailable; skipping chrome trace export
```
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu135
```

## FX

### `torch.fx.passes.splitter_base._SplitterSettingBase` now reads only exact splitter flags from `sys.argv` and never exits the host program ([#205109](https://github.com/pytorch/pytorch/pull/205109))

Host programs such as Torch-TensorRT keep their own `-h`/`--help`. Abbreviated flags such as `--min-acc` are ignored, a bad value raises `argparse.ArgumentError` instead of `SystemExit: 2`, and `--max-acc-splits` is removed. Spell flags in full or pass values to the constructor.

Version 2.15:
```python
>>> sys.argv = ["tool", "--min-acc", "3"]
>>> _SplitterSettingBase().min_acc_module_size
3
```

Version 2.16:
```python
>>> sys.argv = ["tool", "--min-acc", "3"]
>>> _SplitterSettingBase().min_acc_module_size
1
>>> _SplitterSettingBase(min_acc_module_size=3).min_acc_module_size
3
```
<!-- REVIEW: private class; bc breaking or devs? -->

## Dynamo

### `torch.compile` no longer traces three-argument `type(name, bases, namespace)` ([#199605](https://github.com/pytorch/pytorch/pull/199605))

Dynamo used to create the class once at trace time and reuse it on every call. Now a frame making such a call, even from an inlined function, runs eagerly, and `fullgraph=True` raises `torch._dynamo.exc.Unsupported: Dynamic class creation with type`. Create the class outside the compiled function, or, without `fullgraph=True`, in a `torch.compiler.disable` helper.

Version 2.15:
```python
>>> def f(x):
...     C = type("C", (), {"k": 2})
...     return x * C.k
>>> torch.compile(f, fullgraph=True, backend="eager")(torch.ones(2))
tensor([2., 2.])
```

Version 2.16:
```python
>>> torch.compile(f, fullgraph=True, backend="eager")(torch.ones(2))
torch._dynamo.exc.Unsupported: Dynamic class creation with type
```

### `torch.compiler.precompile.capture()` now uses `DynamoTracer` by default instead of `MakeFxTracer` ([#198217](https://github.com/pytorch/pytorch/pull/198217))

A default capture now records many calls, keyword arguments and graph breaks, but `load()` must import `fn`, so an artifact captured from a lambda or a function in the capturing script raises `PrecompileError` in a fresh process. Define `fn` in an importable module, or pass `tracer=MakeFxTracer()` to keep the 2.15 behavior. `torch.compiler.precompile` is a prototype API.

Version 2.15:
```python
with capture(lambda m, x: m(x), artifact_path="m.py", cache_path="m.cache") as cap:
    cap(model, x)
# in a fresh process: works
f = torch.compiler.precompile.load("m.py", "m.cache")
```

Version 2.16:
```python
f = torch.compiler.precompile.load("m.py", "m.cache")
# torch.compiler.PrecompileError: precompile: this artifact was captured from a function defined in the capturing script's __main__ module, ...

# Keep the 2.15 behavior:
from torch.compiler.precompile import MakeFxTracer
with capture(lambda m, x: m(x), artifact_path="m.py", cache_path="m.cache", tracer=MakeFxTracer()) as cap:
    cap(model, x)
```

## Inductor

### `torch.logcumsumexp` rejects integer and bool inputs on every device and under `torch.compile` ([#197808](https://github.com/pytorch/pytorch/pull/197808))

Compiled code used to trace integer inputs, returning a 0-d input unchanged on CPU and crashing in Triton on CUDA. In eager, 0-d and empty integer inputs on CUDA and XPU returned meaningless results. Eager now raises `NotImplementedError` on every device, and compiled code fails while tracing with `logcumsumexp(): input dtype should be either floating point or complex. Got torch.int64 instead.` Cast the input to a floating-point dtype first.

Version 2.15:
```python
>>> x = torch.tensor(3)
>>> torch.compile(lambda t: torch.logcumsumexp(t, 0), fullgraph=True)(x)
tensor(3)
```

Version 2.16:
```python
>>> torch.compile(lambda t: torch.logcumsumexp(t, 0), fullgraph=True)(x)
torch._dynamo.exc.TorchRuntimeError: ... logcumsumexp(): input dtype should be either floating point or complex. Got torch.int64 instead.
>>> torch.compile(lambda t: torch.logcumsumexp(t, 0), fullgraph=True)(x.float())
tensor(3.)
```
<!-- REVIEW: CUDA/XPU eager change not run (CPU only). ATen change; owner may prefer python_frontend. -->

### Triton autotuning configs include `Config.extra_options` in their identity, and non-JSON-serializable `extra_options` raise `TypeError` ([#201695](https://github.com/pytorch/pytorch/pull/201695))

Configs that differed only in `extra_options` used to be deduplicated and could reuse a stale autotuning record. Configs with non-empty `extra_options` now get new autotune cache keys. Values that cannot be JSON-encoded with string keys raise when Inductor hashes the config: `TypeError: Triton Config.extra_options cannot be serialized with sorted JSON keys. Use JSON-serializable values and string dictionary keys.` Use string keys and JSON-serializable values.

Version 2.15:
```python
>>> from torch._inductor.runtime.runtime_utils import triton_config_to_hashable
>>> cfg.extra_options = {"opt": object()}  # cfg is a triton.Config
>>> triton_config_to_hashable(cfg)  # extra_options ignored
(('XBLOCK', 16), ('num_warps', 4), ('num_stages', 1))
```

Version 2.16:
```python
>>> triton_config_to_hashable(cfg)
TypeError: Triton Config.extra_options cannot be serialized with sorted JSON keys. Use JSON-serializable values and string dictionary keys.
```
<!-- REVIEW: Confirm users reach this (user triton.autotune configs, out-of-tree backends); else move to bug fixes. Ran on CPU with a stand-in config. -->

## Ahead-Of-Time Inductor (AOTI)

### The C++ `AOTIModelContainerRunner` constant-management methods now throw `c10::Error` instead of `std::runtime_error` ([#202231](https://github.com/pytorch/pytorch/pull/202231))

C++ code that catches `std::runtime_error` from methods such as `update_constant_buffer_from_cpu` or `swap_constant_buffer` misses these errors; catch `std::exception` or `c10::Error`. Messages now state the cause. Python still raises `RuntimeError`.

Version 2.15:
```cpp
try {
  runner->update_constant_buffer_from_cpu(missing_map, false, true);
} catch (const std::runtime_error& e) {
  // e.what(): "... API call failed at ..."
}
```

Version 2.16:
```cpp
try {
  runner->update_constant_buffer_from_cpu(missing_map, false, true);
} catch (const std::exception& e) {
  // e.what(): "Cannot find constants ... in constants_map!"
}
```

## Export

### Loading a pytree `TreeSpec` now raises `TypeError` when a namedtuple node's saved name resolves to a non-namedtuple class ([#205993](https://github.com/pytorch/pytorch/pull/205993))

This hits saved exported programs and AOTInductor packages whose spec names an edited or re-registered class, which 2.15 loaded wrongly. Regenerate the artifact or register the original class with `torch.utils._pytree._register_namedtuple(cls, serialized_type_name=...)`.

Version 2.15:
```python
>>> node = {"type": "collections.namedtuple", "context": "builtins.tuple", "children_spec": []}
>>> pytree.treespec_loads(json.dumps([1, node]))
TreeSpec(namedtuple, <class 'tuple'>, [])
```

Version 2.16:
```python
>>> pytree.treespec_loads(json.dumps([1, node]))
TypeError: Can't deserialize TreeSpec of namedtuple class builtins.tuple: ... not a namedtuple class.
```

## Quantization

### Remove TorchScript graph-mode quantization (`quantize_jit`, `prepare_jit`, `convert_jit`, their `_dynamic_` variants, `fuse_conv_bn_jit`, `script_qconfig`, `script_qconfig_dict`) from `torch.ao.quantization` and `torch.quantization` ([#201696](https://github.com/pytorch/pytorch/pull/201696))

Imports now fail with `ImportError: cannot import name 'quantize_jit' from 'torch.ao.quantization'` or `No module named 'torch.ao.quantization.quantize_jit'`. Quantize the eager module with PT2E (`torchao.quantization.pt2e`) or FX graph mode.

Version 2.15:
```python
>>> q = quantize_jit(torch.jit.script(model), {"": default_qconfig}, calibrate, [x])
```

Version 2.16:
```python
>>> from torch.ao.quantization.quantize_fx import prepare_fx, convert_fx
>>> prepared = prepare_fx(model, get_default_qconfig_mapping("x86"), (x,))
>>> calibrate(prepared, x)
>>> q = convert_fx(prepared)
```

### Casting to or from a shell dtype (`torch.float4_e2m1fn_x2`, `torch.bits*`, `torch.int1`-`int7`, `torch.uint1`-`uint7`) now raises `NotImplementedError` on every device ([#201300](https://github.com/pytorch/pytorch/pull/201300))

Meta, `FakeTensor` and zero-element casts used to succeed, so `torch.compile` failed later; CUDA hit a device-side assert. Reinterpret the bytes with `.view()` instead.

Version 2.15:
```python
>>> torch.empty(0, dtype=torch.float4_e2m1fn_x2).float()
tensor([])
```

Version 2.16:
```python
>>> torch.empty(0, dtype=torch.float4_e2m1fn_x2).float()
NotImplementedError: Casting from Float4_e2m1fn_x2 to Float is not supported. ...
```
<!-- REVIEW: CUDA/MPS behavior not run. -->

## C++ Frontend

### Remove pre-C++20 `c10` shims and unused includes, and move the accumulate-type traits ([#204637](https://github.com/pytorch/pytorch/pull/204637), [#200676](https://github.com/pytorch/pytorch/pull/200676), [#199203](https://github.com/pytorch/pytorch/pull/199203))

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

### `c10::checked_convert` now throws instead of wrapping negative integers into unsigned types ([#204274](https://github.com/pytorch/pytorch/pull/204274), [#202111](https://github.com/pytorch/pytorch/pull/202111))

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

### Each `GeneratorImpl` now owns its own canonical Python `torch.Generator` wrapper, and `set_pyobj()` is removed ([#205951](https://github.com/pytorch/pytorch/pull/205951))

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

### `std::numeric_limits<c10::Float8_*>::has_denorm` is now a `std::float_denorm_style`, not a `bool` ([#204209](https://github.com/pytorch/pytorch/pull/204209))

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

### Stable ABI kernels whose schema has `SymInt` must take and return `torch::stable::SymInt` (NOT `int64_t`!) once the extension targets 2.16+ ([#205255](https://github.com/pytorch/pytorch/pull/205255))

`SymInt` values now cross the stable ABI as symbolic integers instead of being materialized to `int64_t`, so for any op with `SymInt` in its schema when targeting 2.16+, you must treat the arg or return as a symbolic int, even if the value is concrete. Existing binaries that explicitly target a version below 2.16 will maintain the integer mapping on newer runtimes and will continue working without changing any code, but everyone else should migrate. Otherwise, an `int64_t` kernel will still build but can potentially misread symbolic values and leak them. To migrate, change the C++ types of `SymInt` arguments and returns to `torch::stable::SymInt`, and call `guard_int` where the kernel needs a concrete integer.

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

## CUDA

### For a fixed seed, `exponential_` returns different samples on CUDA, and under `torch.compile` on every device ([#202464](https://github.com/pytorch/pytorch/pull/202464))

The new kernel fixes biased tails. On CUDA, seeded `torch.multinomial` (`num_samples=1` or `replacement=False`), `gumbel_softmax`, and the `Exponential`, `Weibull` and `Pareto` distributions change too. Eager CPU is unchanged. Regenerate seeded reference outputs.

Version 2.15:
```python
>>> f = torch.compile(lambda x: x.exponential_())
>>> torch.manual_seed(0); f(torch.empty(4))
tensor([2.4294, 0.7888, 0.2376, 0.6844])
```

Version 2.16:
```python
>>> torch.manual_seed(0); f(torch.empty(4))
tensor([0.0922, 0.6058, 1.5538, 0.7020])
```
<!-- REVIEW: Ran the compiled CPU example; eager CUDA needs a GPU. -->

### A custom-allocator `torch.cuda.MemPool` used on a device other than the one current at its creation now raises instead of silently using `cudaMalloc` ([#206334](https://github.com/pytorch/pytorch/pull/206334))

This affects `use_mem_pool`, `torch.cuda.graph` and `CUDAGraph.capture_begin`. Create the pool with the target device current; `MemPool.allocator_device` reports its device.

Version 2.15:
```python
>>> pool = torch.cuda.MemPool(alloc.allocator())  # cuda:0 current
>>> with torch.cuda.use_mem_pool(pool, device=1): ...  # used cudaMalloc
```

Version 2.16:
```python
RuntimeError: This memory pool has a custom allocator on device 0 and cannot route allocations on device 1. ...
>>> with torch.cuda.device(1): pool = torch.cuda.MemPool(alloc.allocator())
```
<!-- REVIEW: Needs two GPUs; not run, error text from the diff. -->

## MPS

### `masked_scatter` now requires a `bool` mask on MPS and for meta and fake tensors, as on CPU and CUDA ([#201375](https://github.com/pytorch/pytorch/pull/201375))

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

### `scaled_dot_product_attention` on MPS now reports its Metal kernels as the memory-efficient backend ([#202957](https://github.com/pytorch/pytorch/pull/202957))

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

### MPS ops now reject dtypes that CPU and CUDA reject ([#201260](https://github.com/pytorch/pytorch/pull/201260), [#202601](https://github.com/pytorch/pytorch/pull/202601), [#202942](https://github.com/pytorch/pytorch/pull/202942))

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

## ROCm

### On ROCm, a hipBLASLt or rocBLAS handle is now reused only on the stream it first ran on, which fixes hangs when two streams ran split-K GEMMs on one shared handle ([#202678](https://github.com/pytorch/pytorch/pull/202678))

Each thread now creates its own handles on each new stream, so BLAS handle memory grows with the number of streams (about 25 MiB per hipBLASLt handle). Creating a handle during another thread's global-mode CUDA graph capture, or running a hipBLASLt op on a new side stream inside a capture, now raises or invalidates the capture. Before capturing, call `torch.cuda.current_blas_handle()` or run one BLAS op from each thread on each stream it will use.

Version 2.15:
```python
with torch.cuda.stream(side):
    y = a @ b  # first BLAS op on `side`, may run while another thread captures
```

Version 2.16:
```python
with torch.cuda.stream(side):
    torch.cuda.current_blas_handle()  # before any capture starts
```
<!-- REVIEW: Needs a ROCm GPU and multithreaded capture; snippets not run. Confirm the error when a handle is created mid-capture. -->

### `torch.utils.hipify` no longer rewrites `std::` math calls such as `std::exp` to `::exp`, and `torch.utils.hipify.hipify_python.replace_math_functions` is removed ([#200419](https://github.com/pytorch/pytorch/pull/200419))

ROCm C++ extensions now pass these calls to hip-clang, which supports them; the rewrite was an old hcc workaround. Importing `replace_math_functions` raises `ImportError` and has no replacement; write `::exp` in your source if you need it.

Version 2.15:
```python
>>> from torch.utils.hipify.hipify_python import replace_math_functions
>>> replace_math_functions("y = std::exp(x) + std::floor(z);")
'y = ::exp(x) + ::floor(z);'
```

Version 2.16:
```python
>>> from torch.utils.hipify.hipify_python import replace_math_functions
ImportError: cannot import name 'replace_math_functions' from 'torch.utils.hipify.hipify_python'
```

### On ROCm, MX FP8/FP4 `torch.nn.functional.scaled_mm` with `SwizzleType.NO_SWIZZLE` scales now requires `M` and `N` to be multiples of 16 and `K` a multiple of 128, as `torch._scaled_mm` does ([#201012](https://github.com/pytorch/pytorch/pull/201012))

Shapes that were only multiples of 32 now raise `ValueError`. Pad `K` to a multiple of 128, or on gfx950 use `SwizzleType.SWIZZLE_32_8` scales, which need only `K` to be a multiple of 32.

Version 2.15:
```python
>>> F.scaled_mm(a, b.t(), sa, F.ScalingType.BlockWise1x32, sb, F.ScalingType.BlockWise1x32,
...             swizzle_a=F.SwizzleType.NO_SWIZZLE, swizzle_b=F.SwizzleType.NO_SWIZZLE)  # M=N=32, K=64
tensor(...)
```

Version 2.16:
```python
>>> F.scaled_mm(...)  # same call
ValueError: M, N must be multiples of 16 and K must be a multiple of 128 for NO_SWIZZLE block-wise scaling, got M=32, N=32, K=64
```
<!-- REVIEW: Needs gfx950; error text is from the merged diff; snippets not run. -->

## XPU

### Rename the XPU device property `has_subgroup_matrix_multiply_accumulate_tensor_float32` to `has_subgroup_matrix_multiply_accumulate_tf32` ([#202189](https://github.com/pytorch/pytorch/pull/202189))

The old name queried a nonexistent OpenCL extension and was always `False`; the new name matches the spec and reports real tf32 DPAS support, also in `torch.xpu.get_device_capability()`. The old name now raises `AttributeError`; switch to the new name.

```python
p = torch.xpu.get_device_properties(0)
p.has_subgroup_matrix_multiply_accumulate_tensor_float32  # 2.15: always False
p.has_subgroup_matrix_multiply_accumulate_tf32  # 2.16
```

## Sparse Frontend

### Sparse compressed `out=` and in-place results with non-contiguous `values()` are now written through the view, and raise when the result has a different nnz ([#203228](https://github.com/pytorch/pytorch/pull/203228))

This applies to sparse compressed (CSR, CSC, BSR and BSC) tensors whose `values()` is a non-contiguous view.

`torch.add`, `torch.mm`, `torch.addmm` and `torch.sparse.sampled_addmm` with such an `out=`, and `Tensor.add_`, now write the result through the view on CPU and CUDA. Before, the result was wrong and the storage between the view's elements was overwritten.

When the result has a different nnz, these ops, as well as `torch.mul` with `out=` and `Tensor.mul_`, now raise a `RuntimeError` instead of restriding the view. The exception is a result with nnz 0: then the values shrink to zero elements, as with `Tensor.zero_()`. `Tensor.resize_as_sparse_`, and `Tensor.resize_` / `Tensor.resize_as_` on a sparse compressed tensor, raise the same error when the values change to another non-empty shape. For BSR, BSC and hybrid CSR/CSC (`dense_dim > 0`) tensors with non-contiguous values, `Tensor.resize_` almost always raises.

To get the previous result, call the op without `out=`, or pass an `out=` whose values are contiguous, for example `torch.sparse_csr_tensor(out.crow_indices(), out.col_indices(), out.values().contiguous(), out.shape)`. `out.clone()` is not enough for BSR and BSC tensors with transposed blocks, because the clone keeps their non-contiguous strides.

Version 2.15:
```python
>>> a = torch.tensor([[1., 2.], [3., 4.]]).to_sparse_csr()
>>> values = torch.zeros(4)[::2]  # non-contiguous view
>>> out = torch.sparse_csr_tensor(torch.tensor([0, 1, 2]), torch.tensor([0, 1]), values, (2, 2))
>>> torch.mul(a, a, out=out)  # the result has nnz 4, out has nnz 2
tensor(crow_indices=tensor([0, 2, 4]),
       col_indices=tensor([0, 1, 0, 1]),
       values=tensor([ 1.,  4.,  9., 16.]), size=(2, 2), nnz=4,
       layout=torch.sparse_csr)
>>> out.values().is_contiguous()  # the view was restrided
True
```

Version 2.16:
```python
>>> torch.mul(a, a, out=out)
RuntimeError: resizing the non-contiguous values of a sparse compressed tensor from size [2] to [4] is not supported: the values must be contiguous or already have the same shape as the result. This usually means that out= (or self of an in-place op) has non-contiguous values and a different nnz than the result
```

### Sparse-dense matrix products now honor `torch.use_deterministic_algorithms(True)`: CUDA switches to deterministic cuSPARSE algorithms, and ROCm raises ([#202968](https://github.com/pytorch/pytorch/pull/202968))

This only changes deterministic mode; the default mode is unchanged.

On CUDA, `torch.mm`, `torch.addmm`, `torch.sparse.mm`, `torch.sparse.addmm` and `torch.matmul` with a sparse COO, CSR or CSC operand, `torch.mv` (COO, CSR, CSC), `torch.addmv` (CSR, CSC), `torch.bmm` and `torch.baddbmm` with a batched CSR tensor, and `torch.hspmm` now use deterministic cuSPARSE algorithms. They can be slower: on a matrix with one very dense row, `mm` took 5.8× as long with COO and 17.9× with CSR.

On ROCm, the same calls, except `torch.bmm` with a sparse COO tensor, now raise the nondeterministic-algorithm error, or warn with `warn_only=True`. This includes the backward of `torch.sparse.mm`. hipSPARSE documents no deterministic SpMM algorithm. Before, they ran without an error. To run them anyway, pass `warn_only=True` to `torch.use_deterministic_algorithms`, or turn deterministic mode off around the call.

Version 2.15 (ROCm):
```python
>>> torch.use_deterministic_algorithms(True)
>>> torch.mm(sparse_csr, dense)  # runs, with a nondeterministic algorithm
```

Version 2.16 (ROCm):
```python
>>> torch.use_deterministic_algorithms(True)
>>> torch.mm(sparse_csr, dense)
RuntimeError: addmm_out_sparse_compressed_cuda does not have a deterministic implementation, but you set 'torch.use_deterministic_algorithms(True)'. You can turn off determinism just for this operation, or you can use the 'warn_only=True' option, if that's acceptable for your application. You can also file an issue at https://github.com/pytorch/pytorch/issues to help us prioritize adding deterministic support for this operation.
```

# Deprecations

## JIT

### Deprecate `torch.utils.model_dump`, a TorchScript inspector that can run code stored in a model, with no replacement ([#201214](https://github.com/pytorch/pytorch/pull/201214))

Its functions and command line now emit `FutureWarning`.

Version 2.15:
```python
>>> torch.utils.model_dump.get_inline_skeleton()  # no warning
```

Version 2.16:
```python
>>> torch.utils.model_dump.get_inline_skeleton()
FutureWarning: torch.utils.model_dump is deprecated and will be removed ...
```

## Optimizer

### `Optimizer.load_state_dict` will stop casting optimizer state to the parameter dtype ([#201779](https://github.com/pytorch/pytorch/pull/201779))

A future release will keep the saved dtype of state such as `exp_avg`. Now `load_state_dict` emits `FutureWarning: Optimizer.load_state_dict currently casts non-step state tensors to the parameter dtype ...` when they differ. Use `torch.optim.preserve_state_dtype_on_load()` to opt in now, or `preserve_state_dtype_on_load(False)` to keep casting without the warning.

Version 2.15:
```python
# assuming param dtype is bf16
opt.load_state_dict(sd)  # fp32 state cast to bf16
```

Version 2.16:
```python
opt.load_state_dict(sd)  # same, plus FutureWarning
with torch.optim.preserve_state_dtype_on_load():
    opt.load_state_dict(sd)  # state stays fp32
```

## Distributed (c10d)

### Deprecate `torch.distributed.nn.functional` in favor of `torch.distributed.functional_collectives` ([#200480](https://github.com/pytorch/pytorch/pull/200480), [#200971](https://github.com/pytorch/pytorch/pull/200971))

`gather`, `scatter`, `reduce`, `all_to_all` and `_all_gather_base` now warn, as the module's other functions already did. The replacement supports autograd and `torch.compile`; for `gather`, `scatter` and `reduce` the warning names the closest equivalent. The deprecated module's backward is also wrong for reductions other than `SUM`: for example, `all_reduce` with `PRODUCT` or `MAX` returns a gradient of 1.

Version 2.15:
```python
>>> torch.distributed.nn.functional.reduce(t, dst=0)  # no warning
```

Version 2.16:
```python
>>> torch.distributed.nn.functional.reduce(t, dst=0)
FutureWarning: torch.distributed.nn.functional.reduce is deprecated, use torch.distributed.functional_collectives.all_reduce instead.
>>> torch.distributed.functional_collectives.all_reduce(t, "sum", group)
```

## Distributed RPC

### Deprecate `torch.distributed.rpc` ([#203464](https://github.com/pytorch/pytorch/pull/203464))

`init_rpc` now warns `FutureWarning: torch.distributed.rpc is deprecated since 2.16`. Use Monarch, Ray or gRPC instead; RRef, distributed autograd and `DistributedOptimizer` have no replacement.

Version 2.15:
```python
rpc.init_rpc("w0", rank=0, world_size=1)
```

Version 2.16:
```python
rpc.init_rpc("w0", rank=0, world_size=1)  # FutureWarning
```

## Linear Algebra Frontend

### The MAGMA dependency will be removed from CUDA builds in 2.17

PyTorch 2.16 is the last release whose CUDA builds include MAGMA. No CUDA linear algebra op uses it anymore (see the MAGMA entry under Backwards Incompatible Changes), so in the next release (2.17) CUDA builds and wheels will no longer include MAGMA, `torch.cuda.has_magma` will be `False` on them, and the build instructions will no longer ask CUDA source builders to install it. On CUDA, `torch.backends.cuda.preferred_linalg_library("magma")` no longer selects MAGMA in 2.16; use the default backend. ROCm is unaffected: ROCm wheels already ship without MAGMA, and ROCm source builds with MAGMA installed keep using it.

## Profiler

### `with_modules=False` now warns in `torch.profiler.profile` and `torch.autograd.profiler.profile` ([#202437](https://github.com/pytorch/pytorch/pull/202437))

`with_modules` was deprecated in 2.15, but only `True` warned. Any value now emits `FutureWarning: with_modules is deprecated and will be removed in a future release; stop passing it.` Remove it; `with_stack=True` records `nn.Module` events in eager mode.

Version 2.15:
```python
with torch.profiler.profile(with_modules=False):  # no warning
```

Version 2.16:
```python
with torch.profiler.profile(with_modules=False):  # FutureWarning
with torch.profiler.profile():  # no warning
```

## FX

### `torch.fx.experimental.symbolic_shapes.constrain_unify` is deprecated; use `torch._check(a == b)` instead ([#202698](https://github.com/pytorch/pytorch/pull/202698))

It now emits a `FutureWarning`, and unequal plain integers raise `RuntimeError` instead of `AssertionError`.

Version 2.15:
```python
>>> constrain_unify(5, 6)
AssertionError: Expected 5 == 6
```

Version 2.16:
```python
>>> constrain_unify(5, 6)
FutureWarning: `torch.fx.experimental.symbolic_shapes.constrain_unify` is deprecated, please use `torch._check(a == b)` instead.
RuntimeError: Expected cond to be True, but got False. ...
>>> torch._check(a == b)  # use instead
```

## Inductor

### Deprecate the CUTLASS options under `torch._inductor.config.cuda` and `torch._inductor.config.xpu`; set them on `torch._inductor.config.cutlass` instead ([#204027](https://github.com/pytorch/pytorch/pull/204027))

The `cuda` and `xpu` copies were independent of `config.cutlass`; they are now aliases of it and emit a `FutureWarning` such as `torch._inductor.config.cuda.cutlass_max_profiling_configs is deprecated and use cutlass.cutlass_max_profiling_configs instead.` On XPU builds, `cutlass.cutlass_dir` now defaults to `third_party/sycl-tla`.

Version 2.15:
```python
>>> torch._inductor.config.cuda.cutlass_max_profiling_configs = 2
>>> torch._inductor.config.cutlass.cutlass_max_profiling_configs
None
```

Version 2.16:
```python
>>> torch._inductor.config.cutlass.cutlass_max_profiling_configs = 2
```

### Deprecate setting the `batch_linear_lhs` fusion in `torch._inductor.config.pre_grad_fusion_options`; set it in `post_grad_fusion_options` ([#201951](https://github.com/pytorch/pytorch/pull/201951))

The fusion now runs after the joint graph is built. A `pre_grad_fusion_options` entry still works but logs `Fusion option batch_linear_lhs is post-grad; running it post grad. Move it from pre_grad_fusion_options to post_grad_fusion_options.` In 2.15 the post-grad key raised `KeyError: 'batch_linear_lhs'`.

Version 2.15:
```python
torch._inductor.config.pre_grad_fusion_options = {"batch_linear_lhs": {}}
```

Version 2.16:
```python
torch._inductor.config.post_grad_fusion_options = {"batch_linear_lhs": {}}
```

## XPU

### Deprecate C++ `at::xpu::getGlobalIdxFromDevice` and `XPUHooksInterface::getGlobalIdxFromDevice`, to be removed in 2.18 ([#204022](https://github.com/pytorch/pytorch/pull/204022))

The XPU device index now equals the SYCL index within the platform. Calls warn at compile time (`... is deprecated since 2.16`); use the device index directly.

```cpp
auto idx = at::xpu::getGlobalIdxFromDevice(device_index);  // 2.15
auto idx = device_index;  // 2.16
```

# New Features

## Python Frontend

- Support `torch.Event(..., interprocess=True)`, including on CUDA, and passing events between processes with `torch.multiprocessing` ([#193090](https://github.com/pytorch/pytorch/pull/193090), [#193178](https://github.com/pytorch/pytorch/pull/193178), [#193132](https://github.com/pytorch/pytorch/pull/193132))

## torch.nn

- Add `mode="inter-area"` to `F.interpolate` on CPU, matching OpenCV's `INTER_AREA` resize ([#205844](https://github.com/pytorch/pytorch/pull/205844))

## Autograd

- Add `disallow_implicit_grad_accumulation=True` to `Tensor.backward`, `torch.autograd.backward` and `torch.autograd.grad` to raise if the autograd engine would implicitly sum gradients due to a tensor being used multiple times during the forward ([#203413](https://github.com/pytorch/pytorch/pull/203413))

## Distributed

- Support MXFP8 block scaling in the fused async-TP ops `fused_all_gather_scaled_matmul` and `fused_scaled_matmul_reduce_scatter` ([#205970](https://github.com/pytorch/pytorch/pull/205970))
- Add `torch.distributed.BackendBase` for writing c10d backends in Python, and document custom backends ([#200689](https://github.com/pytorch/pytorch/pull/200689))

## Distributed (c10d)

- Add per-collective NCCL configuration: `nccl` and `nccl-lazy` collectives take a `config` argument (NCCL 2.31+, e.g. with nccl4py 0.5.0+, or RCCL 2.31+ on ROCm), also under functional collectives and `torch.compile` ([#194826](https://github.com/pytorch/pytorch/pull/194826), [#199224](https://github.com/pytorch/pytorch/pull/199224), [#202250](https://github.com/pytorch/pytorch/pull/202250))
- Add the public `torch.distributed.functional_collectives` module ([#200479](https://github.com/pytorch/pytorch/pull/200479))
- Add opt-in TLS to `TCPStore`, with certificates or TLS 1.3 pre-shared keys, and NCCL TCP socket encryption (NCCL 2.32.3+) via `ProcessGroupNCCL.Options.encryption_psk` ([#204159](https://github.com/pytorch/pytorch/pull/204159), [#204294](https://github.com/pytorch/pytorch/pull/204294), [#204291](https://github.com/pytorch/pytorch/pull/204291))
- Add a Mooncake backend, peer notifications, buffer slicing and multi-peer endpoints to the experimental `torch.distributed._transport` API ([#202780](https://github.com/pytorch/pytorch/pull/202780), [#202536](https://github.com/pytorch/pytorch/pull/202536), [#204136](https://github.com/pytorch/pytorch/pull/204136))
- Support `NCCLSymmetricMemory` on ROCm (RCCL 2.30.4+) ([#192524](https://github.com/pytorch/pytorch/pull/192524))

## Distributed FSDP2

- Add `FSDPModule.set_custom_all_reduce()` to replace the HSDP or `replicate()` gradient all-reduce ([#203312](https://github.com/pytorch/pytorch/pull/203312))
- Add `FSDPModule.set_unshard_in_current_stream()` to issue all-gathers on the current stream ([#202343](https://github.com/pytorch/pytorch/pull/202343))
- Add experimental native collective copies for faster `Shard(1)`/`Shard(2)` parameters via `torch.distributed.fsdp.experimental` ([#197701](https://github.com/pytorch/pytorch/pull/197701))

## Profiler

- Export Zstandard-compressed Chrome traces by passing a `.zst` path to `export_chrome_trace`. It is faster than gzip and needs `zstandard` or `pyzstd`; without either it raises `ImportError` (2.15 wrote uncompressed JSON to the path) ([#200614](https://github.com/pytorch/pytorch/pull/200614))

## FX

- Add `torch.fx.Tracer.wrap_aliases` (default `False`) to also leaf `torch.fx.wrap` functions where they are imported with `from ... import` or aliased ([#203608](https://github.com/pytorch/pytorch/pull/203608))

## Dynamo

- Extend the prototype `torch.compiler.precompile`: `DynamoTracer` captures graph breaks, recompiled variants and keyword arguments across calls, with `save()` checkpoints and a `summary()` coverage report. `no_compilation()` makes any compilation or autotuning in a serving process raise `PrecompileError`, and `load(..., allow_serve_time_compiles=True)` compiles calls the artifact does not cover ([#198138](https://github.com/pytorch/pytorch/pull/198138), [#198227](https://github.com/pytorch/pytorch/pull/198227), [#198942](https://github.com/pytorch/pytorch/pull/198942))

## Inductor

- Add experimental FlyDSL FlexAttention forward and backward backends for ROCm gfx950, selected with `flex_attention(..., kernel_options={"BACKEND": "FLYDSL"})`; the default `"AUTO"` backend never picks them ([#194309](https://github.com/pytorch/pytorch/pull/194309), [#193854](https://github.com/pytorch/pytorch/pull/193854))

## Ahead-Of-Time Inductor (AOTI)

- Run AOTInductor models as CUDA graphs: compile with `inductor_configs={"aot_inductor.cudagraphs": True}`, then call `run_with_lazy_cuda_graphs` on the loaded model (also in C++ and the C API). Each new input shape runs eagerly once, then is captured and replayed; models unsafe to capture fail to compile with the reason ([#202229](https://github.com/pytorch/pytorch/pull/202229), [#202231](https://github.com/pytorch/pytorch/pull/202231), [#202228](https://github.com/pytorch/pytorch/pull/202228))
- Load and run AOTInductor packages on PrivateUse1 (out-of-tree) devices ([#204396](https://github.com/pytorch/pytorch/pull/204396))

## Composability

- Add an experimental C++ `FakeTensorMode`: with `CPP_FAKETENSOR=1`, `FakeTensorMode()` returns `torch._subclasses.fake_tensor.CppFakeTensorMode`, which `torch.compile`, `make_fx`, AOTAutograd and `torch.export` can trace with ([#203092](https://github.com/pytorch/pytorch/pull/203092), [#205160](https://github.com/pytorch/pytorch/pull/205160), [#204979](https://github.com/pytorch/pytorch/pull/204979))
  <!-- REVIEW: opt-in and unfinished; announce in 2.16 or keep in not user facing? -->

## Quantization

- Add the `torch.float8_e5m3fnu` dtype (NVIDIA UE5M3 block scales) on CPU and CUDA, without arithmetic ([#201269](https://github.com/pytorch/pytorch/pull/201269))
- Add `torch.nn.functional.quantize_tensor` and `quantize_tensor_dual` for MXFP8 quantization ([#199022](https://github.com/pytorch/pytorch/pull/199022))
- Add `HistogramObserver(consider_full_range=True)` to keep the full range when it has lower error ([#201172](https://github.com/pytorch/pytorch/pull/201172))

## C++ Frontend

- Add stable ABI conversions between C++ values and Python objects, such as layouts, strings and generators ([#205956](https://github.com/pytorch/pytorch/pull/205956), [#205955](https://github.com/pytorch/pytorch/pull/205955), [#205958](https://github.com/pytorch/pytorch/pull/205958))
- Add 15 stable ABI ops, including `mm_out`, `flip`, `masked_select`, `slice`, `empty_strided`, `nonzero` and `roll` ([#197441](https://github.com/pytorch/pytorch/pull/197441), [#205574](https://github.com/pytorch/pytorch/pull/205574), [#205765](https://github.com/pytorch/pytorch/pull/205765))
- Add `Tensor::is_conj()`, `is_neg()`, `is_inference()`, `torch::stable::InferenceMode` and `STABLE_TORCH_WARN(_ONCE)` to the stable ABI ([#203726](https://github.com/pytorch/pytorch/pull/203726), [#205395](https://github.com/pytorch/pytorch/pull/205395), [#200065](https://github.com/pytorch/pytorch/pull/200065))
- Add stable ABI `torch::stable::cpublas` (`brgemm` and others), `cpu::get_cpu_capability` and a CUDA BLAS handle shim ([#204470](https://github.com/pytorch/pytorch/pull/204470), [#206496](https://github.com/pytorch/pytorch/pull/206496), [#206529](https://github.com/pytorch/pytorch/pull/206529))
- Make `TransposeType`, `Math.h`/`zmath.h` functions and `HeaderOnlyArrayRef` printing header-only ([#204244](https://github.com/pytorch/pytorch/pull/204244), [#195038](https://github.com/pytorch/pytorch/pull/195038), [#200425](https://github.com/pytorch/pytorch/pull/200425))
- Add `torch::stable::add` to the stable ABI ([#196762](https://github.com/pytorch/pytorch/pull/196762))

## Release Engineering

- Add CUDA 13.5 (`cu135`) wheels and libtorch for Linux x86_64, Linux aarch64 and Windows, and CUDA 13.5 Docker images ([#204391](https://github.com/pytorch/pytorch/pull/204391), [#204828](https://github.com/pytorch/pytorch/pull/204828), [#205032](https://github.com/pytorch/pytorch/pull/205032))

- ROCm wheels are built for ROCm 10.1 and 10.2; ROCm 7.14 and 10.0 wheels are no longer published ([#196753](https://github.com/pytorch/pytorch/pull/196753), [#200409](https://github.com/pytorch/pytorch/pull/200409), [#201967](https://github.com/pytorch/pytorch/pull/201967))

  Users on ROCm 7.14 or 10.0 should upgrade ROCm or stay on PyTorch 2.15. Nightlies add a `rocm-preview` index for AMD's preview ROCm SDK (Python 3.12+); releases do not.

  Version 2.15:
  ```bash
  pip install torch --index-url https://download.pytorch.org/whl/rocm7.14  # or rocm10.0
  ```

  Version 2.16:
  ```bash
  pip install torch --index-url https://download.pytorch.org/whl/rocm10.1  # or rocm10.2
  ```

## CUDA

- Add `MemPool.from_py_allocator` for Python allocator callbacks, and `torch.cuda.LocalizedAllocator` for one locality domain of a multi-domain GPU (`cuda.bindings` 13.4+) ([#199638](https://github.com/pytorch/pytorch/pull/199638), [#199127](https://github.com/pytorch/pytorch/pull/199127), [#200427](https://github.com/pytorch/pytorch/pull/200427))
- Add `torch.cuda.execute_on_streams` to fork work across streams, including green-context ones, and join it ([#199128](https://github.com/pytorch/pytorch/pull/199128))
- Add `torch.cuda.HostMemPool` to route a thread's pinned host allocations to its own pool ([#200762](https://github.com/pytorch/pytorch/pull/200762))
- Add stream-ordered `GdsFile.load_storage_async`/`save_storage_async`; `load_storage`/`save_storage` now sync the current stream and return bytes moved ([#197571](https://github.com/pytorch/pytorch/pull/197571))
- Add Blackwell UE8M0 block scaling with packed MN x K4 scales to `torch.nn.functional.scaled_mm` ([#199528](https://github.com/pytorch/pytorch/pull/199528))
- Add `CUDAGraph.set_raw_cuda_graph_exec()` to install a user-instantiated executable graph ([#205608](https://github.com/pytorch/pytorch/pull/205608))

## cuDNN

- Add `torch.nn.attention.enable_cudnn_sdp_python()` to serve cuDNN SDPA from the `nvidia-cudnn-frontend` Python package (1.32.3+); unsupported cases use the built-in path ([#195981](https://github.com/pytorch/pytorch/pull/195981), [#205573](https://github.com/pytorch/pytorch/pull/205573))

## MPS

- Add `torch.linalg.eig`, `torch.linalg.eigvals` and `adaptive_avg_pool3d` on MPS ([#201244](https://github.com/pytorch/pytorch/pull/201244), [#201754](https://github.com/pytorch/pytorch/pull/201754))
- Support MXFP8 and NVFP4 in `scaled_mm` and add `scaled_grouped_mm` on MPS, with `float8_e8m0fnu` and `float4_e2m1fn_x2` dtypes ([#205758](https://github.com/pytorch/pytorch/pull/205758), [#206066](https://github.com/pytorch/pytorch/pull/206066), [#205690](https://github.com/pytorch/pytorch/pull/205690))

## ROCm

- Add an opt-in CK-Tile grouped GEMM backend for fp16 and bf16 `torch.nn.functional.grouped_mm` on ROCm, enabled with `ROCM_ALLOW_GROUP_GEMM_CK_TILE=1` and tuned for MI300X and MI355X ([#200307](https://github.com/pytorch/pytorch/pull/200307), [#200640](https://github.com/pytorch/pytorch/pull/200640))
- Add MX FP8/FP4 and NVFP4 `scaled_mm` on gfx1250. MX calls there require `SwizzleType.SWIZZLE_128` scales; unswizzled calls, which gave wrong results for K > 128, now fail ([#202192](https://github.com/pytorch/pytorch/pull/202192))

## XPU

- Expanded Support for Attention and Mixture-of-Experts (MoE) Workloads: Support SDPA training via oneDNN, FlashAttention forward/backward, oneDNN-backed `grouped_mm` and `scaled_grouped_mm`, FP8 blockwise scaling, and INT4 weight-only matmul with BF16/FP16 activations on Intel GPUs ([#162454](https://github.com/pytorch/pytorch/pull/162454), [#181559](https://github.com/pytorch/pytorch/pull/181559), [#195427](https://github.com/pytorch/pytorch/pull/195427))
- Enhanced Multi-Process GPU Memory Sharing (API unstable): Share expandable memory segments and `torch.Event` across processes on Intel GPUs ([#201169](https://github.com/pytorch/pytorch/pull/201169), [#201041](https://github.com/pytorch/pytorch/pull/201041), [#193165](https://github.com/pytorch/pytorch/pull/193165))
- Expanded XPU Profiler Coverage for Multi-GPU and Distributed Workloads: Show GPU-to-GPU copies with source and destination devices, host-side waits for GPU synchronization, and oneCCL collectives in `torch.profiler` traces on Intel GPUs ([#198861](https://github.com/pytorch/pytorch/pull/198861), [#200960](https://github.com/pytorch/pytorch/pull/200960), [#204080](https://github.com/pytorch/pytorch/pull/204080))
- Fast Static Kernel Launcher for TorchInductor on XPU: Add a fast launch path for statically launched Triton kernels, reducing host overhead of `torch.compile` workloads on Intel GPUs ([#200916](https://github.com/pytorch/pytorch/pull/200916), [#201004](https://github.com/pytorch/pytorch/pull/201004))
- Expanded AOT Binary Support for Intel GPUs: Add initial AOT build support for upcoming Crescent Island (CRI) and Nova Lake-S (NVL-S) platforms; full validation is pending hardware and software stack readiness ([#206469](https://github.com/pytorch/pytorch/pull/206469))

# Improvements

## JIT

- Support float8, float4 and unsigned dtypes in the C++ unpickler, and pickling in the lite interpreter
- Add C++ flag `torch_jit_release_simple_executor_graph` to free compiled executor graphs
- Show element types in custom-op schema errors for lists and tuples

## Python Frontend

- Support complex dtypes in `torch.arange`
- Explain why each overload rejected the call in "invalid combination of arguments" errors, and stop listing `xla` in unknown-device errors
- Accept tensor `low` and `high` in the experimental stateless RNG `torch.func._random.uniform`
- Support N-D and broadcast batch dimensions in `FlopCounterMode`'s SDPA formulas

## torch.nn

- Add deterministic CUDA backward for 2-D bilinear `F.interpolate` and `CTCLoss`

- Allow `flex_attention` on PrivateUse1 devices and 5-D `bicubic` `F.grid_sample` on XPU

- Raise a device-mismatch error for convolution input and weights on different devices

- Accept a sequence of dims in the `F.normalize` type stub

- Add an optional `grad_logsumexp` input to `aten::_flash_attention_backward`, so a loss that uses the logsumexp returned by flash attention gets its gradient with the FA4 backend; FA2, FA3, ROCm and XPU raise `NotImplementedError` when it is set
  <!-- REVIEW: SDPA flash-attention op change, not AOTInductor; the op is private, so it may belong in not user facing unless a public API exposes it -->

## Optimizer

- Add a meta kernel for fused `AdamW` with a tensor `lr`, avoiding OOMs during DTensor sharding propagation

## Autograd

- Accept any `Mapping` of tensors, such as a `state_dict`, as `inputs` to `torch.autograd.grad` and `backward`
- Make `torch.utils.checkpoint` device-agnostic, so `privateuse1` backends work without patching it

## Distributed

- Add `loss_kwarg_mbs` (per-microbatch loss kwargs) to pipeline `step()`, and `register_post_metadata_inference_cleanup()`
- Share FX graph cache entries and `fx_graph_runnable` repros across ranks under `compile_on_one_rank`

## Distributed (c10d)

- Add functional `reduce`, `gather`, and `scatter` (with autograd) in `torch.distributed._functional_collectives`, autograd for functional `broadcast`, and backward for `avg` `reduce_scatter` and `product` `all_reduce`
- Reuse NVSHMEM teams, take `group_name` in NCCL symmetric memory ops, and add Triton `reduce` on ROCm
- Enable async tensor parallelism and UALink fabric-handle IPC on ROCm
- Add `ProcessGroupNCCL.NCCLConfig.nvls_host_mode`, `register_mem_pool` on `nccl-lazy`, and NCCL kernel metadata in CUDA graph traces
- Let Python `Work` subclasses override more methods and implement `get_future_result()` for Gloo and `fake`, and keep `Backend.Options` subclasses across `split_group`
- Fire process group hooks for `split_group`, `new_window` and `reconfigure`, and record Gloo in Flight Recorder
- Build the libuv `TCPStore` backend on Windows, where it is now the default
- Support `topk_weights` gradients in the experimental token-switch MoE dispatch

## Distributed Checkpointing

- Support compressed-tensors MXFP4 weights in `QuantizedHuggingFaceStorageReader`
- Report the exit code or signal of crashed async checkpoint processes

## DTensor

- Add a `dtype` argument to `torch.nn.utils.get_total_norm`, and fix `torch._foreach_norm(..., dtype=...)` on DTensors
- Support `Shard(0)` `GroupNorm` backward

## Distributed FSDP2

- Support uneven `Shard(i > 0)` parameters
- Add `FSDPModule.get_all_gather_copy_in_stream()` to order copies after CPU-offload transfers
- Register FSDP2 custom ops for all backends, such as MPS and PrivateUse1
- Keep `grad_dtype` fixed so a compiled backward does not upcast low-precision gradients

## TorchElastic

- Make the elastic agent's exit-barrier timeout configurable (`--exit-barrier-timeout`)
- Assign rendezvous ranks in natural host order (`node2` before `node10`; zero-padded hostnames keep the same order)

## Linear Algebra Frontend

- Add an `out=` variant of `torch._grouped_mm` so exported programs can use out variants
- Support `torch._weight_int4pack_mm` on ROCm RDNA3, RDNA4 and gfx1250, and speed it up on CDNA

## Profiler

- Add `XPU_SYNC` events and overhead API ids to XPU traces, and limit `XPU_DRIVER` to launches and memory ops
- Report the ROCm runtime's fill and copy kernels (`__amd_rocclr_*`) as `gpu_memset`/`gpu_memcpy` events with memset and memcpy names, as on CUDA, and record grid and block sizes for kernels without a launch call, such as HIP graph replays
- Read CUDA event graph node IDs from CUPTI 13.5 in Cuspy

## FX

- Preserve `torch.fx.traceback.annotate` across graph breaks under `torch.compile`, recompiling per annotation value

- Support runtime assertions in Inductor's FX wrapper backend

- Make the deprecated `guard_size_oblivious` a thin wrapper over `guard_or_false`/`guard_or_true` and remove the remaining size-oblivious reasoning from symbolic shapes (the `size_oblivious` arguments of `ShapeEnv` methods, `ShapeEnv.size_like`); `torch._check_is_size` is now equivalent to `torch._check(i >= 0)`
  <!-- REVIEW: symbolic shapes change in torch.fx.experimental.symbolic_shapes, labeled jit only by mistake; `guard_size_oblivious` already raised the same FutureWarning in 2.15 (verified), but its answers change, so the owner may want bc breaking -->

## Dynamo

- Capture more models with `torch.compiler.precompile`, including graph breaks in callees, `exec`-generated code, `autograd.Function`, custom ops and DDP; run misses in eager-fallback frames eagerly; accept `mode=`/`options=` in `capture()`

- Ship compiled and user Triton kernels with their autotuning results in precompile artifacts, warn at capture about custom ops a fresh process may not register, make capture errors consistent across tracers, and type `Capture` calls

- Load compile packages (precompile, `aot_compile`, `caching_precompile`) on GPUs with the same architecture, not only the same name

- Support most `bytearray` methods and `complex` subclasses in compiled regions

- Trace more builtins and object-model features, such as `mappingproxy`, `Class.mro()`, unbound builtin methods, `singledispatch`, `datetime` and function attributes

- Support `hasattr`, hashing and `issubclass` on `autograd.Function` classes, and `ctx.set_output_grad_dtype` and `ctx.needs_input_grad` in compiled ones

- Avoid recompiles and graph breaks from integer arithmetic on inputs, dynamic slices, `mappingproxy` reads after dict mutation, and symbolic bools passed to ops such as `F.scaled_dot_product_attention`

- Let `scan` bodies take aliased inputs that are not mutated, and honor activation checkpointing and SAC policies inside them
  <!-- REVIEW: #203334/#203534 change what scan bodies save, and some SAC tags/context_fns now raise; BC note? -->

- Explain more recompile reasons: tensor-subclass metadata, tuple-iterator length, and dict keys added after tracing

- Let out-of-tree accelerators customize attention fusion, TF32 matmul policy, capturable optimizers, CUDA Graph Trees and Triton `TensorDescriptor` factories

- Raise for an event recorded on a stream with a graph-input mutation only if the event escapes the compiled region

- Name `TORCH_TRACE` logs by `RANK` under torchelastic before `torch.distributed` initializes

## Inductor

- Define Triton kernels in Inductor's generated Python wrapper as module-level `@triton.jit` functions instead of source strings, and emit only the imports the wrapper uses, so output code is easier to read and edit
  <!-- REVIEW: Tools that scrape `async_compile.triton(` from output code no longer find kernels; BC note? (not run: needs GPU) -->

- Support dynamic shapes in the NVGEMM backend for `mm`, `addmm`, `bmm`, NVFP4/MXFP8 scaled mm and grouped GEMM

- Let `torch.compiler.precompile` artifacts serve without compiling by freezing their Triton and C++ kernels

- Add Inductor configs `max_autotune_gemm_min_sms` (GEMM templates on GPUs with few SMs), `max_autotune_reduction`, `avoid_modular_indexing`, `avoid_32bit_indexing_guards`, `reinplace_whenever_possible`, `reorder_for_peak_memory_preserve_collective_order`, and `cpp.extra_cflags`/`cpp.extra_ldflags`

- Make deterministic and `batch_invariant` results independent of autotuned block sizes, and add `triton.enable_fp_fusion`

- Match eager bitwise for `sigmoid`, `relu` and float-to-small-integer casts under `numerics="strict"` on NVIDIA GPUs

- Allow `combo_kernels`, `max_autotune_pointwise` and `max_autotune_gemm` in `torch.compiler.nested_compile_region` config patches

- Cache FX graphs that contain ordered effectful custom ops (`with_effects`)

- Add lowerings for `adaptive_avg_pool2d` backward and, on every backend including CPU, for jagged/padded-dense conversions

- Enable the B2B GEMM pass, `pad_mm` and the flex decoding split-KV heuristic on non-CUDA devices

- Support flex GEMM on SM110 and add the Radeon PRO W7900 and GB300 Max-Q to Inductor's device table

- Add FlyDSL MXFP8 grouped GEMM choices for `F.scaled_grouped_mm` on ROCm gfx950, and keep the Triton `mm` template when decompose-K is on

- Add Triton as a decompose-K partial-BMM backend (`triton.decompose_k_bmm_backends`)

- Include the default persistent-reduction config in the max-autotune search

- Apply Conv-BN eval fusion to convolutions with string `padding`

- Support `triton.enable_pdl` in the static Triton launcher

- Add module and weight names to provenance `kernel_information.json`, and the kernel name to `nan_asserts` failures

- Make `backend="cudagraphs"` skip graphs with CPU nodes instead of failing; `override_cudagraphs(fwd=True)` now only warns under `cpp_wrapper`, `fx_wrapper` or AOT
  <!-- REVIEW: Is the override_cudagraphs(fwd=True) change under cpp_wrapper/fx_wrapper/AOT a fix or a bc breaking change? -->

- Support pointwise and reduction tiling over more than three dimensions with `torch._inductor.config.triton.max_tiles > 3` (default unchanged)

- Add `torch._inductor.config.trace.provenance_profiler_markers` (`TORCHINDUCTOR_PROVENANCE_PROFILER_MARKERS=1`) to emit a profiler event tying each kernel launch to its provenance debug handle

## Ahead-Of-Time Inductor (AOTI)

- Support `torch.bmm` with `out_dtype` and ops that return tensor lists in AOTInductor and `cpp_wrapper`
- Support `aot_inductor.weight_use_caching_allocator` on XPU
- Report the actual accelerator, not CUDA, in generated AOT repros
- Record runtime-only GEMMs and dynamic-shape entries in TunableOp results for AOTInductor models

## Composability

- Add a core ATen decomposition for `aten._trilinear` (used by `nn.Bilinear`) so Inductor lowers it to batched matmuls
- Add meta implementations for `torch.histogram`, so it works with fake tensors, export and symbolic tracing
- Propagate `c10::BackendMeta` from real tensors to fake tensors, so PrivateUse1 backends keep their backend metadata under `torch.compile`

## C++ Frontend

- Use the in-process fast symbolizer by default for C++ stack traces, restoring file and line info
- Support MTIA in stable ABI `DeviceType` conversions
- Add `C10_LIFETIMEBOUND` and `[[nodiscard]]` to `c10` containers and `weak_intrusive_ptr` to flag dangling references and dropped results
- Add `torch::stable::call_dispatcher`, which additionally tracks the extension's `TORCH_TARGET_VERSION`, prefer it to calling `torch_call_dispatcher` directly

## Release Engineering

- Windows CUDA wheels now load the CUDA runtime libraries from NVIDIA's PyPI packages instead of bundling them

  The wheels no longer ship CUDA DLLs in `torch\lib`, which brings the Windows CUDA 13.2 wheel from about 2 GB down to about 540 MB. Like the Linux wheels, they depend on `cuda-toolkit`, `cuda-pathfinder`, `nvidia-cudnn-cu13` and `nvidia-cusparselt-cu13`, which `pip install` adds, and `import torch` loads the libraries through `cuda-pathfinder`. Installs that skip dependencies (`--no-deps`, or a copied `torch` wheel) warn `cuda-pathfinder is not installed or is unable to find DLLs; falling back to CUDA DLLs from the torch package.` or `cuda-pathfinder is unable to find <lib> lib in the current python environment or sys PATH variable`; install the dependencies too.

- Upgrade cuDNN to 9.28.1 and NCCL to 2.32.3 in the CUDA wheels

- Upgrade the XPU wheels to Intel Deep Learning Essentials 2026.2, OMIX 0.5.0 and `intel-pti` 1.2.1, and ship one `cp312-abi3` XPU Triton wheel for Python 3.12+

- Build the Python 3.15 and 3.15t wheels against the final CPython 3.15 release

- Raise the minimum `typing-extensions` to 4.15.0

- Shrink the CUDA wheels by compressing their ahead-of-time compiled CuTeDSL and Triton kernels

- Install torch's pinned dependencies as their own layer in the official Docker images, so pulling a newer nightly image re-downloads only the torch, torchvision and torchaudio layer when the pins have not changed: about 0.7 GB of the 3.6 GB CUDA 13.2 runtime image, instead of nearly all of it

## CUDA

- Add a cuBLASLt backend for `scaled_grouped_mm` with FP8 tensorwise, groupwise and Hopper block scaling
- Reuse memory between CUDA graph captures and their conditional node bodies
- Make CUDA `median(dim)` and `nanmedian(dim)` deterministic, returning the first tied index
- Release the GIL during `UntypedStorage.copy_`; retry cuBLAS handle creation on allocation failure
- Support `MemPool` with `cudaMallocAsync`, and report requested pinned allocation sizes in memory snapshots
- Add `pci_bus_id`, `pci_device_id`, `pci_domain_id` to device-properties stubs
- Upgrade NVSHMEM to 3.8.0
- Annotate the batched memcpy nodes that CUDA 13.5 can capture in CUDA graphs, so `torch.cuda.graph` kernel annotations cover them

## cuDNN

- Size the cuDNN convolution benchmark workspace only from configurations within the benchmark limit

## CPU (x86)

- Compute vectorized CPU kernel tails with masked vector ops, which can change their last bits
- Upgrade oneDNN to 3.14.1

## CPU (AArch64)

- Match x86 AVX2 numerics in NEON `layer_norm` and `group_norm` statistics

## MPS

- Add MPS `legendre_polynomial_p`, `airy_ai` and `segment_reduce`
- Support fp8 dtypes, Helion kernels and large fused kernels in `torch.compile` on MPS
- Support uneven adaptive average pooling, 64-bit `linalg.cross` indexing and more deterministic backward ops on MPS
- Run `nn.LSTM` in lower precision under `torch.autocast("mps")`
- Add `torch.mps.Stream.query()`, `Stream(device=...)`, `Event` stream arguments and `torch.backends.mps.is_mpp_available()`
- Add `mps_large_alloc_threshold_mb` to `PYTORCH_ALLOC_CONF`
- Shrink macOS `libtorch_cpu.dylib` by about 111 MiB
- Name the overflowing value in MPS range errors

## ROCm

- Upgrade AOTriton to 0.15b, adding gfx1250 and initial gfx1170/gfx1171 support and fixing SDPA issues on gfx950, gfx1100 and gfx1201

- Extend gfx1250 support to hipBLASLt on newer runtimes, rocSHMEM and CK SDPA

- Add gfx1170/gfx1171 support for hipBLASLt, FP8 `scaled_mm` and `_weight_int4pack_mm`

- Support rowwise FP8 `torch._scaled_mm` on Windows

- Honor stream priorities in captured CUDA graphs on ROCm 10.2+

- Support `CUDAExtension(dlink=True)` and `dlink_libraries`

- Add device-side `alltoall` and `broadcast` to the rocSHMEM Triton backend

- Expose `shared_memory_per_block_optin` in `torch.cuda.get_device_properties()`

- Add channels-last `conv3d` to Inductor's CK convolution backend and skip grouped convolutions there

- Add opt-in round-to-nearest TF32 rounding on MI300 with `TORCH_GFX942_ENABLE_RN=1`
  <!-- REVIEW: the PR calls this path private; confirm the env var should be advertised. -->

- Add `torch.cuda.get_device_properties().xcc_count`, the number of XCCs (accelerator complex dies) on AMD Instinct GPUs; it is `None` on CUDA builds and before ROCm 7.0

- Add fp32 support to the ROCm CK-Tile grouped GEMM backend on gfx942 and gfx950

- Re-enable Inductor's Origami GEMM heuristics on ROCm 10.0 and newer when `rocm-origami` 0.0.3 or newer is installed; older versions log a warning and disable Origami

## XPU

- Support `zero_()` for bit and float4 dtypes, `sspaddmm.out`, `torch.hash_tensor(out=)` and unsigned `_foreach_copy_`
- Support `torch.histogramdd` on XPU
- Support bicubic interpolation in 3D (5-D input) `F.grid_sample` on XPU
- Support the `aot_inductor.weight_use_caching_allocator` option on XPU
- Improve XPU UT coverage across core, operator, `nn`, sparse, quantization, Inductor, functorch, export, distributed and profiler (87 PRs, including [#197120](https://github.com/pytorch/pytorch/pull/197120), [#201841](https://github.com/pytorch/pytorch/pull/201841), [#198474](https://github.com/pytorch/pytorch/pull/198474), [#193175](https://github.com/pytorch/pytorch/pull/193175), [#195700](https://github.com/pytorch/pytorch/pull/195700), [#193412](https://github.com/pytorch/pytorch/pull/193412), [#197182](https://github.com/pytorch/pytorch/pull/197182), [#196466](https://github.com/pytorch/pytorch/pull/196466))
- Support `FakeTensorMode` on hosts without an XPU device
- Support `torch.from_dlpack(x, device=x.device)` for XPU tensors
- Match XPU telemetry APIs such as `torch.xpu.utilization` to the right device by UUID, including on Windows with both integrated and discrete GPUs

## Complex Frontend

- Extend the experimental, opt-in complex support in `torch.compile` (`torch._functorch.config.enable_complex_wrapper = True`) to `torch.fft` ops, `torch.linalg` ops such as `det`, `qr`, `svdvals` and `eigvals`, `index_put`, `index_copy` and `index_fill`, and more ops including `lerp`, `logsumexp`, `roll`, `tril`, `addcmul` and `vdot`. These previously failed to compile with `Multiple dispatch failed for ...; all __torch_dispatch__ handlers returned NotImplemented`

## Sparse Frontend

- Support `keepdim=True` in full-reduction norms of sparse COO tensors (`torch.linalg.vector_norm`, `torch.norm` and `Tensor.norm`), and `dtype` in `torch.linalg.vector_norm` and in `torch.norm` and `Tensor.norm` with a numeric `p`, which raised before

# Bug Fixes

## JIT

- Fix wrong results from fused float32 `round` in NNC, negative-`dim` `narrow` in Static Runtime and C++ `Module::deepcopy(device)`

## Python Frontend

- Fix biased `torch.multinomial` samples for float16 and bfloat16, and support more than 2**24 categories
- Fix wrong results from CPU `torch.gather` with expanded int32 indices and from CUDA `torch.split_with_sizes_copy(..., out=...)` with transposed inputs
- Fix `Future.set_exception` storing the exception as a value; `torch.futures.collect_all`, `wait` and RPC now see the failure
- Improve the accuracy of `torch.special` Bessel and Airy functions and of `torch.erfinv`
- Fix `torch.from_file(..., shared=True)` overwriting a file's first byte, and `torch.save` crashing on Windows ARM64 when `write()` raises
- Fix `Tensor.const_data_ptr()` on redispatching tensor subclasses, and the `Tensor.size` and `permute` signatures in `torch.overrides.get_testing_overrides()`
- Fix `torch.utils.collect_env` crashes with xpu-smi 2.x and on localized Windows
- Drop the misleading "on CPU" from `torch.sort` and `torch.topk` dtype errors
- Fix `torch.segment_reduce` losing precision for float16 and bfloat16 inputs on CPU and CUDA by accumulating in float

## torch.nn

- Fix CPU `F.interpolate` with output width 1, ROCm nearest 2-D backward and `grid_sample` on huge inputs
- Fix mixed-dtype `huber_loss` backward, zero `binary_cross_entropy_with_logits` gradients for large logits, cuDNN `CTCLoss` with strided `log_probs`, and oversized reduced `mse_loss`/`smooth_l1_loss` outputs
- Fix CUDA `layer_norm`/`rms_norm` half-precision weight gradients past 65,536 rows and nonzero `LayerNorm` output on constant rows
- Fix SDPA misaligned-address errors, a mem-efficient backward segfault with CUDA graphs, cuDNN `varlen_attn` `q` gradients for fused QKV views, and pickling of `SDPBackend`
- Fix memory errors in `rrelu_with_noise` and CUDA `adaptive_avg_pool3d`; allow zero-channel `adaptive_avg_pool3d` input

## Optimizer

- `swa_utils.update_bn` now resets every submodule to its own training mode (not the root module's training mode)

## Distributed

- Fix pipeline hangs on ROCm with a shared P2P group, and `Can't detach views in-place` in split-backward schedules
- Fix RNG op compile failures and skipped joint-graph pattern passes under `compile_on_one_rank`
- Fix eager `DeviceMesh` subgroup rank order, and eager `init_device_mesh` on backends without split support such as XCCL
- Fix intermittent `Cannot call numel() on tensor with symbolic sizes/strides` compiling DDP

## Distributed (c10d)

- Fix hangs and races in the `nccl` backend around timeouts, `shutdown()`, `shrink_group`, `barrier()`, `reconfigure()` and CUDA graphs
- Fix `split_group` crashes and errors with `device_id` groups and Python `Backend` subclasses
- Fix memory leaks, deadlocks and wrong results in symmetric memory, including on ROCm
- Raise clear symmetric memory errors during CUDA graph capture, for a long `TMPDIR`, or with NCCL older than 2.28
- Fix a `TCPStore` warning, `PrefixStore` barrier timeouts, and garbled log addresses
- Fix `gather_single`, FP8 `broadcast` and `comm_name` in the `nccl` backend
- Fix a Gloo deadlock under `torch.compile`
- Fix `FakeProcessGroup` collectives breaking backward
- Fix NIXL transport hangs; always enable the progress thread and remove the broken `enable_prog_thread` argument
- Fix Mooncake transfers in `torch.distributed._transport` sometimes never completing
- Retire Flight Recorder entries for coalesced P2P ops at batch completion
- Fix token-switch MoE dispatch crashes and offsets, and the `nccl4py` entry point
- Fix the `nccl` backend registering every new CUDA caching-allocator segment with each NCCL communicator on its device, which slowed allocation. As with the previous `nccl` implementation, default-pool segments are registered only with `TORCH_NCCL_USE_TENSOR_REGISTER_ALLOCATOR_HOOK=1`, and an invalid value now warns instead of terminating the process

## Distributed Checkpointing

- Fix staging DTensors whose local tensor is an offset view
- Fix `QuantizedHuggingFaceStorageReader` loading only part of each MXFP4 tensor
- Fix `set_optimizer_state_dict` with `flatten_optimizer_state_dict=True` not reporting missing state under `strict=True`
- Fix `get_state_dict` raising for parameters whose `grad_dtype` differs from their dtype
- Fix `HuggingFaceStorageWriter` with non-contiguous tensors, and invalid headers from safetensors consolidation
- Fix `FileSystemWriter` reporting success when a writer thread failed

## DTensor

- Fix `copy.deepcopy`, `torch.save` and pickling of DTensors whose local tensor is an offset view (`invalid python storage` errors)
- Fix DTensor random ops: identical values on every shard for `exponential_`, `log_normal_`, `geometric_` and `multinomial`, and wrong gradients when compiled under activation checkpointing
- Fix missing sharding strategies for pooling backward and for ops whose decomposition asserts
- Fix wrong results from fp16/bf16 norm overflow (zeroing `clip_grad_norm_` gradients), `Partial` inputs holding NaN or inf, empty-`dim` reductions, and `_scaled_mm` with 2D scales
- Fix `AttributeError` loading a cached compiled DTensor program built with `compile_on_one_rank`

## Distributed FSDP2

- Fix integer `reshard_after_forward` failing with groups unused in backward or `Shard(i > 0)` parameters
- Fix size-1 shard groups dropping all-gather extension payloads and dividing gradients twice

## Distributed Sharded

- Fix `ShardedGradScaler` not backing off the scale with CPU-offloaded gradients

## TorchElastic

- Fix the elastic agent ignoring `shutdown_timeout` when stopping workers

## Linear Algebra Frontend

- Fix wrong forward-mode AD for `householder_product`, `triangular_solve` and `cholesky_solve`, and limit `cholesky_solve` derivatives to the triangle it reads
- Fix `torch.linalg.lstsq` on empty inputs, including `gelsd`/`gelss` segfaults, and on CUDA when `A`'s batch broadcasts
- Fix wrong CUDA results from batched `solve_triangular` with very wide `B`, and `eig` overwriting column-major inputs
- Fix batched `inv`, `solve`, `qr`, `cholesky` and related ops failing with over 65535 matrices
- Fix inaccurate small singular values from `svd` and memory errors in batched `eigh` on ROCm
- Fix `torch.geqrf(..., out=...)` restriding empty `out` tensors of the right shape
- Fix TunableOp reusing GEMM solutions tuned for another epilogue or bias layout, and holding its results file open

## Profiler

- Fix a segfault at exit when a profiler is left running, including with `profile_all_threads`, and ROCm profiler crashes during trace processing and teardown
- Fix wrong timestamps for CPU events that end after the trace stops, on Windows and macOS builds without Kineto, and for events recorded before clock calibration
- Fix `record_shapes=True` attaching the wrong inputs and collective metadata to later ops after an op takes a tensor with inaccessible data, such as a CUDA graph tree output or an activation checkpointing placeholder
- Fix CUDA event-record correlation with CUDA 13 and hangs on older drivers
- Fix compressed exports dropping files Kineto writes next to the trace, wrong `External id`s on XPU events in the Python exporter, Cuspy buffer decoding and `.pftrace` exports, and a spurious `Unknown activity type` warning
- Fix expandable segments in the memory visualizer timeline

## FX

- Fix `GraphModule` codegen for keyword arguments named like Python keywords, and unpickling graphs with `cond`, `while_loop`, `scan` or `flex_attention`
- Fix `torch.fx.wrap` tracing with patches already applied, lazy imports, or imports on other threads
- Fix `make_fx` misplacing `torch.autocast` blocks in nested pre-dispatch traces, and recursing forever with DTensor
- Fix `KeyError` and wrong names when re-registering pytree types without `serialized_type_name`
- Fix wrong dynamic-shape results for `round()` of a `SymInt` with negative `ndigits`, `x < x`, float guards, and stale cached answers
- Fix Inductor's FX wrapper backend with symbolic extern kernel arguments, dtype views and Triton constexpr arguments
- Fix the `remove_identity` pass leaving an `nn.Identity` registered under several names

## Dynamo

- Fix stale graphs from missing guards on dict truthiness, shadowed submodules, reused hook addresses, subclass methods, rebound code, new dict keys, constants and `caching_precompile` globals

- Fix wrong branches for non-constant truthiness, `Tensor`/`SymInt` comparisons with `IntEnum` members, and `hasattr` on subclass methods

- Fix `TorchFunctionMode` support: `has_torch_function*`, `handle_torch_function`, and modes applied twice

- Match eager Python results for `functools.wraps`, container subclasses, `deque`, `copy`, `itertools`, `dict` and `OrderedDict`, `repr()`, class keywords such as `metaclass=`, and NumPy `quantile`
  <!-- REVIEW: #205724 not reproduced: class definitions in compiled code still raise `Invalid call to __build_class__` on 2.15 and 2.16; which code reaches it? -->

- Raise eager's exceptions instead of graph breaking or crashing on invalid builtin calls such as `int(x, base)`, `range(0, 1, 0)`, `setattr` on read-only attributes, or `C(42)` without `__init__`

- Fix `torch.full` with a tensor `fill_value`: wrong inferred dtype, and accepting tensors eager rejects

- Fix crashes with `Enum`, `lru_cache`, generators, symbolic `__bool__`, new `nn.Parameter`s, long functions, `out=` keywords, `bool(compiled_model)` and `aot_compile`

- Fix resuming after graph breaks on Python 3.13 and 3.14

- Fix streams and devices: `synchronize(None)` crashes, `torch.cuda.synchronize()` using device 0, out-of-tree `current_stream()`, wrong-device streams, stream subclasses and stale stream objects
  <!-- REVIEW: #199407 names no user-visible symptom; confirm or move to not user facing. -->

- Fix `config.patch()` leaving unset keys overridden and Dynamo overwriting `torch._inductor.config.deterministic`

- Fix memory leaks that kept tensors and tracing state alive after compilation, including nested `torch.compile`

- Fix wrong gradients from a dropped custom `jvp` of an `autograd.Function` and from compiled autograd with `None` gradients

- Fix `torch.compiler.is_compiling()` and `is_exporting()` returning `True` in every thread, and guard-evaluation races and crashes

- Fix wrong source locations in graph-break messages and spurious warnings

- Run `weakref.finalize` registry calls eagerly; under `fullgraph=True` they now raise `Unsupported`
  <!-- REVIEW: fullgraph=True now rejects weakref.finalize methods that used to trace; BC note? (not run) -->

- Fix precompile artifacts breaking other threads, failing to capture or load (custom ops, graph breaks), missing frames, and never recording CUDA graphs
  <!-- REVIEW: after #204619, serving loops that keep outputs must clone them or call cudagraph_mark_step_begin(); BC note? -->

- Fix tracing hanging under a fake default process group

- Fix wrong results, crashes and recompiles with experimental `nested_graph_breaks=True`

- Fix `torch.compiler.nested_compile_region` reusing one compiled region inside and outside `torch.autocast`, which gave wrong dtypes and gradients

## Inductor

- Fix wrong results from `addmm`/`baddbmm` with NaN bias and `beta=0` or non-default `alpha`/`beta`, and `addmm` failing with `out_dtype`

- Fix FlexAttention wrong GQA decoding results, nested captured-index backward errors, faults and compile failures on SM 10.x/12.x, and CPU crashes with view inputs

- Fix CUDA graph bugs under `mode="reduce-overhead"`, graph partitioning and `override_cudagraphs`: `NameError`s, CPU outputs moved to CUDA, cache-hit assertions, uninitialized `torch.cat` output and dropped input asserts

- Fix user-defined Triton kernels losing `reset_to_zero`, `restore_value`, `maxnreg`, `ctas_per_cga` and helper `@triton.jit` options, and mishandling `NamedTuple` constexprs, defaulted parameters and aliased arguments

- Fix max-autotune errors and wrong picks with negative-offset views, extern fallbacks, MI300X epilogues, CUDA graph and XPU timings, and sample inputs

- Fix silently wrong results from mutation and aliasing: views read after a mutation, reinplacing, `inplace_buffers`, duplicate outputs, CPU scatter fusion, `torch.cat` view reuse and `resize`

- Fix numerical errors: Triton min-int floor division, truncated float64 constants, symbolic `torch.full`, scalar rounding, fp16 reductions, prologue NaNs and long-K `decompose_k` (new `triton.decompose_k_max_k_per_split`)

- Fix dynamic-shape compile failures in `ModularIndexing` (including a 2.15 regression), the pattern matcher, slices, persistent TMA matmul, `libdevice.floor`, `scan`/`map`, memory pools and FLOP estimation

- Fix compile errors for positional-argument `add`/`sub`/`var`, 0-d `scatter`, zero-scale attention, tensorless `nested_compile_region`, `float8_e8m0fnu`, the `MultiheadAttention` fast path, grouped fp16 bitcasts and MPS `torch.roll`

- Raise eager's error for out-of-domain `binary_cross_entropy` inputs, and fix 0-d CPU tensors fused into GPU kernels

- Fix C++ backend fusion errors, FP16/BF16 two-output reductions, GCC 15 on Apple M4, clang++ 21 headers and intermittent `cannot execute 'cc1plus'`

- Fix races and wrong results with programmatic dependent launch (`triton.enable_pdl`)

- Fix ROCm wrong results in CK `_scaled_mm`, `addmm` and conv-transpose, FlyDSL GEMM and negative-offset inputs, plus RDNA heuristics, dropped AMD compiler options and Origami overrides

- Fix NVGEMM, CuTeDSL, QuACK and CUTLASS GEMM failures on newer NVIDIA GPUs, oversized shared memory or tensor memory, and uncompilable Blackwell TMA configs
  <!-- REVIEW: #201773 (tensor-memory check) cites only an internal link; confirm its symptom. -->

- Follow `torch.backends.cudnn.conv.fp32_precision` for TF32 in Triton convolution templates

- Fix compiled `conv2d` backward `grad_input` strides differing from eager

- Fix wrong results from GEMM prologue fusion, `triton.multi_kernel` name reuse and `remove_noop_ops` at storage offsets

- Fix compiled graphs, gradients and frozen weights staying alive after compilation

- Fix corrupted gradients in `torch.cond` backward and autotuned subgraphs

- Fix `Input tensor must have contiguous last dimension` from compiled flash attention

- Fix `batch_linear_lhs` miscompiling around `as_strided` views and aliased outputs

- Fix the `triton.native_matmul` lowering with `out_dtype`, `alpha=0` and mm/bmm fusion

- Fix the B2B GEMM pass using TF32, forcing FP16 outputs and failing with dynamic shapes

- Fix reinplaced scatters running on the default stream instead of the current stream

- Fix collective bucketing accepting plans that create graph cycles

- Fix `Cubin file saved by TritonBundler not found` when rebuilding a static launcher

- Fix the FLOP counter and partitioned-scatter memory budget on XPU

- Keep Inductor deterministic mode on after the first compiled frame; `torch.set_deterministic_debug_mode("warn")` and `"error"` now enable it
  <!-- REVIEW: Does the `set_deterministic_debug_mode` change need a bc breaking entry? -->

- Fix split scans (such as a long-row `cumsum`) failing to compile in Triton with int64 indexing

- Fix out-of-bounds `as_strided` in compile-time autotuning with unbacked symbols by giving related size hints consistent values

- Fix the reinplacing pass analyzing later candidates with stale aliasing and layout metadata

- Cap the number of dynamic-shape sub-kernels per combo kernel, fixing `RecursionError` and very long compiles for large dynamic `torch.cat`

## Ahead-Of-Time Inductor (AOTI)

- Fix wrong results from constant folding of non-contiguous views, bad weights after a failed fold, and `swap_constant_buffer` stalls
- Fix runtime heap corruption on concurrent loads, a `while_loop` segfault, a fallback-kernel memory leak, and `dlclose()` with live threads
- Fix AOTInductor compile failures from device-side asserts during autotuning, `Precomputed grid not found`, shared kernel names and stale lazy-autotune wrappers
- Fix C++ wrapper build errors with TMA descriptors on CUDA 13, descriptor scratch memory, `embed_kernel_binary=True`, and custom ops returning `Tensor[]?`
- Fix stable ABI view ops returning a copy for tensors with the conjugate or negative bit set
- Fix AOTInductor loading on macOS, temp-dir leaks on Windows, and a needless `libgomp` dependency on Linux

## Export

- Fix exported `no_grad` and `autocast` regions: grad mode leaking after an exception, dropped `no_grad` around `torch.cond`, and `SpecViolationError` on save or load
- Fix `torch.export.save` and `load` for `SymBool` inputs and outputs, empty outputs, and custom ops returning a tensor plus a bool or `SymInt`
- Fix exported programs that use `torch.vmap` or `torch.func.jvp`
- Fix `torch.export.unflatten` raising `AttributeError` after subgraph deduplication
- Fix `run_decompositions` removing global fake-tensor rules
- Fix `torch.export` and `torch.compile` pinning inherited fp32 precision settings
- Fix export of `torch.autocast` blocks in strict mode and inside `torch.cond` when only the autocast makes input dtypes match

## AOTDispatcher

- Fix `torch.cond` accepting a branch output that aliases an input when the branch mutates an operand; it now raises the usual aliasing error
- Fix min-cut partitioner failures with `compile_on_one_rank`, activation memory budgets, selective checkpointing, and checkpointed code that simplifies away
- Fix joint tracing and cache misses for nested `torch.compiler.nested_compile_region` subgraphs
- Fix `misaligned address` crashes in training graphs with effectful ops
- Fix loaded compiled artifacts packing saved tensors twice under inlined saved tensors hooks

## Composability

- Fix compiled `softshrink`, `native_dropout_backward` and `multi_margin_loss` decompositions to match eager
- Fix wrong strides from the `nn.TransformerEncoderLayer` fast-path meta kernel and an `AttributeError` in `_weight_int4pack_mm` on plain meta tensors
- Treat `uint8` indices as masks and reject `int8` indices with `IndexError` in fake/meta `index` and `index_put`
- Fix `torch.library.custom_op` and `register_kernel` with several `device_types` running the last device's kernel everywhere
- Fix `torch.compile(dynamic=True)` crashes in `scatter`/`scatter_add` with `out=` and in `squeeze_(dim)`
- Raise `NotImplementedError` in compiled `torch.rand`, `rand_like` and `uniform_` for integer, `bool` and float8 dtypes, as eager does
- Fix `make_fx` of `run_and_save_rng_state` on out-of-tree backends, and fake tracing on `xpu`/`mps` in builds without them
- Fix `storage_offset()` returning 0 for tensors made symbolic by `resize_` or `_make_wrapper_subclass`
- Make `copy.copy` of `OpOverload`, `OpOverloadPacket` and `HigherOrderOperator` return the operator itself, like `copy.deepcopy`
- Fix FakeTensor shape inference for the `log_sigmoid_forward` buffer on MPS and out-of-tree (PrivateUse1) backends, which made `torch.compile` and export fail with `MetadataMismatchError ... Shapes torch.Size([0]) and torch.Size([4]) are not equal!`

## Quantization

- Fix `torch.equal` overreading `quint2x4` storage

- Fix `torch.float8_e8m0fnu` casts rounding some float32 subnormals up to 2^-126
  <!-- REVIEW: Numerics change; promote to bc breaking? -->

## Foreach

- Support unsigned integer dtypes in CUDA `_foreach_copy_`, and fix a segfault in `_foreach_copy` with mismatched list lengths and in-place foreach ops on complex inputs under `torch.compile`

## ONNX

- Fix `torch.onnx.export(..., dynamo=True)` emitting invalid models for int32 quantization and boolean `add`, and raising `UnicodeEncodeError` with `verbose=True`

## C++ Frontend

- Fix `cpp_extension.load()` on `.cu` sources on Windows with CUDA 13
- Fix link errors for `at::meta::` functions of in-place ops such as `at::meta::relu_`

## Build Frontend

- Fix `import torch` on Windows failing on a stray or broken DLL in `torch\lib`

- Re-enable FBGEMM in Windows x64 builds, restoring the `x86` and `fbgemm` quantized engines
  <!-- REVIEW: unverified on Windows; check `supported_engines` in the 2.16 wheels. -->

- Fix `build_ext -j` producing empty C++ extensions

- Fix source builds with GCC 15.1/15.2 on AArch64 SVE, GCC 16.1, musl libc, and `USE_ITT=ON` without ITT

- Fix `torch.__config__.show()` reporting GCC 4.2 for Clang builds

## Release Engineering

- Fix `pip check` rejecting `nvidia-cusparselt-cu13` after installing the Linux aarch64 CUDA wheels
- Fix wrong results from cuBLAS fixed-point emulated matmuls and cuBLASLt grouped GEMMs in the Linux CUDA 13.2 wheels by requiring cuBLAS 13.4.3.11, and update the CUDA 13.4 wheels to CUDA 13.4.3
- Update MKL to 2026.2.0 in x86 wheels, fixing `torch.linalg.svd` raising `LinAlgError` on clustered singular values

## CUDA

- Fix int32 overflow in `adaptive_max_pool2d`, `max_pool3d`, `sort`, `topk` and memory-efficient attention
- Fix wrong results with some strides in `index_put_`, `embedding(max_norm=...)` and `adaptive_avg_pool2d`
- Fix races in `nn.Embedding` and memory-efficient attention backward, and out-of-bounds reads in masked softmax backward, `im2col`, `vol2col` and depthwise `conv3d`
- Fix `dropout` reusing random numbers in the next random op; seeded masks change
- Fix half/bfloat16 `index_add_` and `scatter_add_` turning adjacent `-0.0` into `+0.0`
- Raise `NotImplementedError` instead of wrong results when mixing `float4_e2m1fn_x2` with other dtypes
- Fix crashes in `split_with_sizes_copy`, `avg_pool2d` backward, `CTCLoss` and int4 matmul on pre-sm_80 GPUs
- Fix `get_device_properties(i)` clock rates reading the current device, and `c10::Event` destruction creating a CUDA context
- Fix CUDA graph capture with conditional nodes, lazy RNG init and allocator frees
- Fix a GIL deadlock with custom `MemPool` allocators, green-context stream races, incomplete per-pool snapshots, and `c10::GetAllocator(kCUDA)` ignoring pluggable allocators
- Fix CUDA IPC hangs during `ipc_collect()` and import of expandable-segment tensors
- Fix CuTeDSL kernel overrides not registering with CuTeDSL 4.8.1

## cuDNN

- Fix cuDNN RNNs running in float16 under bfloat16 `autocast`, and illegal memory accesses for `torch.cudnn_convolution` inputs under 3 dimensions
- Fall back from cuDNN SDPA on SM 10.7 GPUs with cuDNN older than 9.25

## CPU (x86)

- Fix overflow in MKLDNN bf16/fp16 `zero_()` and wrong subnormals in CPU flash attention's `exp`
- Fix wrong results from the first parallel unary op (`sqrt`, `cos`, `exp`, ...) in a process, caused by a race in oneMKL initialization

## CPU (AArch64)

- Fix bf16/fp16 rounding errors in vectorized FMA (NEON, SVE, some x86 paths) and AArch64 `reciprocal` and `rsqrt`; last bits of results may change

## MPS

- Fix MPS numerics and NaN propagation in complex math, special functions, activations, pooling and `Adam`
- Fix wrong MPS results in convolutions, pooling, interpolation, `cumsum`, `ctc_loss`, `mv`, `unique_consecutive` and ops on huge tensors
- Raise clear MPS errors for out-of-memory, invalid BCE inputs and unsupported dtypes
- Fix MPS copies into unaligned views, a NumPy copy deadlock, and cache key collisions
- Fix `torch.compile` failures and wrong results on MPS
- Make MPS available on virtualized Apple GPUs, such as GitHub-hosted macOS runners, which were skipped with the warning `Skipping device ... that does not support Metal 2.0`

## ROCm

- Fix CK attention: wrong causal results with unequal query/key lengths, dropout backward failing with `expected scalar type UInt64 but found Long`, gfx950 flash backward errors, and varlen ignoring `seqused_k`
- Fix SDPA backward rejecting head dims above 192 on gfx1200
- Fix wrong CK GEMM results before gfx950 and a CK `torch._grouped_mm` segfault
- Fix hipBLASLt split-K GEMM hangs on new handles
- Fix size-dependent results from mixed-dtype ops such as `x_bf16.add_(y_f32)`
- Fix `sort` and `argsort` failing on expanded bool tensors
- Fix MIOpen convolutions failing under graph capture or with large workspaces, and `ctc_loss` NaN gradients
- Fix TunableOp failing on GPUs hipBLASLt does not support, such as gfx103X
- Fix `torch.cuda.device_count()` returning 0 for GPU UUIDs in `HIP_VISIBLE_DEVICES`
- Fix `torch.cuda.power_draw()` returning watts instead of the documented milliwatts
- Fix `torch::cuda::is_available()` in Windows LibTorch and `at::cuda::getDeviceFromPtr` on host pointers
- Fix a profiler segfault at exit and missing kernel events in short sessions
- Fix `torch.utils.cpp_extension` builds on Windows, with ROCm in `/usr`, and with libhipcxx
- Fix `file_system` sharing in `torch.multiprocessing` and expandable-segment IPC
- With `torch.backends.cuda.preferred_blas_library("ck")` on ROCm, hand GEMMs that CK cannot run to the default BLAS backend instead of raising `device_gemm ... does not support this GEMM problem`, honor `beta` in `addmm`/`baddbmm` (the bias was dropped), enable fp16 on gfx9, and stop fp16 and fp64 GEMMs returning uninitialized memory
- On ROCm, re-check on every call whether `addmm` may use hipBLASLt, so switching the preferred BLAS backend at runtime takes effect

## XPU

- Fix inaccurate free memory reported by `torch.xpu.mem_get_info`
- Fix `torch.xpu.device_count()` returning and caching a wrong count when called from multiple threads before XPU initialization
- Fix errors when using XPU streams created with low or high priority
- Fix concurrent XPU graph captures on different streams overwriting each other's RNG offsets
- Fix nested `torch.xpu.use_mem_pool()` not routing allocations to the innermost pool
- Fix NaNs in SDPA on XPU by upgrading oneDNN to v3.14.2
- Fix FlexAttention backward on XPU under autocast with mixed Q/K/V dtypes
- Fix `F.grouped_mm` failing on XPU with zero-size inputs, as when no tokens are routed to any expert in MoE
- Fix int4 weight-only matmul with non-contiguous inputs
- Fix NaNs and `DEVICE_LOST` errors after `torch.xpu.empty_cache()` on Windows with pre-Battlemage GPUs such as Arc A770M
- Fix `import torch` failing with `DLL load failed` in Windows venvs with XPU wheels
- Fix `cpp_extension` SYCL builds with open-source DPC++
- Fix `torch.xpu.device_count()` ignoring `ONEAPI_DEVICE_SELECTOR` before XPU initialization, which made `init_process_group()` pick an XCCL backend that then failed to initialize
- Fix XPU synchronization events in profiler traces showing as "404: Not found"

## Accelerator

- Fix `torch.amp.GradScaler()` disabling itself on XPU and MPS; it now defaults to the current accelerator
  <!-- REVIEW: bc breaking, as for ShardedGradScaler? -->

- Fix `torch.Stream` contexts not switching the current device

- Honor the `blocking` argument of `torch.Event`, which was accepted but ignored; C++ `c10::EventFlag` values are now combinable bit flags, such as `EventFlag::TIMING | EventFlag::BLOCKING`

## Mobile

- Fix TorchScript `torch.device(type, index)` raising errors or ignoring the index
- Fix mobile builds wrapping overflowing storage sizes, mishandling kernel overrides, and failing in `vector_norm` with pre-2.15 selective builds

## Sparse Frontend

- Fix silently wrong results from `torch.addmm` with sparse compressed tensors: on CUDA with a sparse CSR `input` and sparse CSR or CSC `mat1` and `mat2` when `beta != 0` and the sparsity pattern of `input` differs from that of `mat1 @ mat2`, and on CPU and CUDA with sparse CSC `input`, `mat1` and `mat2` when the result has a different nnz than `input`
- Fix wrong values when converting a sparse COO tensor with non-contiguous indices, such as one built from a transposed `(nnz, 2)` coordinate list, to CSR or BSR
- Fix `INTERNAL ASSERT FAILED` from `torch.bmm` and `torch.baddbmm` with batched sparse CSR inputs on CUDA, which now return the product, and from `torch.sspaddmm` with a non-sparse `self` or `out`, which now raises a clear error
- Fix a crash (SIGFPE on x86) in sparse COO `mul` when a sparse dimension has size 0, or when the product of the sparse sizes is a multiple of 2^32, such as 65536 × 65536

# Performance

## JIT

- Speed up TorchScript alias analysis and C++ (un)pickling

## Python Frontend

- Parallelize CPU copies of transposed 2-D tensors, up to 50x faster

## torch.nn

- Speed up CPU `uint8` `F.interpolate` on Arm and for channels-last views like `hwc.permute(2, 0, 1)[None]` (output now channels-last)
  <!-- REVIEW: moved from bc breaking; only strides change. -->

- Speed up CUDA and ROCm `layer_norm`/`rms_norm` backward and the CuTeDSL `rms_norm` kernels
  <!-- REVIEW: when do CuTeDSL kernels run? -->

- Speed up CPU `F.fold`/`F.unfold` backward, ROCm `upsample_bilinear2d` and CUDA `max_pool2d` backward

## Optimizer

- Speed up foreach `Rprop` by computing gradient signs with horizontally fused `torch._foreach_sign` vs per-tensor `sign`

## Autograd

- Speed up `mean` backward and cut its memory use; its gradient is now an expanded view, as with `sum`
- Reduce the overhead of autograd thread-local state

## Distributed

- Free each pipeline microbatch's loss graph after its backward to lower peak memory

## Distributed (c10d)

- Stop `get_future()` on `nccl` work from blocking the stream, restoring DDP overlap
- Place Mooncake transport host memory on its NUMA node

## Distributed Checkpointing

- Speed up `FsspecReader` loads from async filesystems such as `gs://` and `s3://`

## DTensor

- Reduce `any`/`all` on sharded DTensors locally before all-reducing, speeding up `trunc_normal_` init

## Distributed FSDP2

- Cut memory and copies on size-1 shard meshes, and speed up the mixed-dtype gradient copy-in up to 3x

## Linear Algebra Frontend

- Speed up CUDA `torch.linalg.lu_factor` for unpivoted and rectangular batches, and fix all-NaN columns
- Use oneDNN for `torch._int_mm` on AArch64 CPUs with SVE and I8MM, up to 70x faster

## Profiler

- Reduce profiler overhead per op, with `record_shapes=True`, and from CUDA runtime and driver API records

## FX

- Reinplace `auto_functionalized` outputs of mutable custom ops before decomposition, avoiding extra clones

## Dynamo

- Speed up tracing of Python-heavy code by 1.4x to 1.7x
- Reduce per-call overhead of guards, stream loading and backend lookup

## Inductor

- Reduce compile time on large graphs in kernel metadata caching, index simplification, fusion, reinplacing and template precompilation
- Fuse epilogue-only template inputs, shared-kernel template fusions, fixed-lane reduction consumers, padded-row producers and native matmul row reductions
- Speed up reductions and combo kernels, and add opt-in `triton.split_reductions_as_grid` and `triton.sm100_outer_reduction_r0_block_8`
- Remove redundant `cat`/`split`, `slice`/`slice_scatter`, precision casts, dtype conversions and buffer copies, and restore the pointwise `cat` lowering
- Extend partitioned scatter to `index_add`, `scatter_add`, `scatter_reduce` and `index_put`, and add `reinplace_scatter_chain_threshold`
- Realize expensive producers of wide broadcasts, and hoist size-only `FloorDiv` out of kernel indexing
- Speed up NVIDIA GEMMs with Blackwell templates on Jetson Thor, new configs, dynamic-shape host-side TMA and less QuACK overhead
- Speed up FlexAttention on ROCm with XCC remapping (`NUM_XCCS`) and Origami configs, and prune ROCm GEMM autotuning configs
- Clamp out-of-range FlexAttention captured-buffer indices instead of wrapping them
- Reduce Triton launch overhead on XPU and under the profiler, and add Triton mm templates for Intel Xe2+
- Add opt-in C++ backend flags (`cpp.sqrt_without_errno`, `cpp.simd_horizontal_reduction`, `cpp.force_inline_welford`, `cpp.vec_exp_u20`, `cpp.enable_cpu_flash_attention_decomposition`)
- Fuse the `mul(scale)` masked SDPA pattern, and speed up `max_pool2d_with_indices_backward`
- Use reciprocal multiplies in CuTeDSL code, and pool unbacked-size buffers in memory planning
- Speed up compiled `torch.topk` on CUDA for `k` up to 16 over last-dim rows of up to 1024 elements by decomposing it into fused argmax rounds; with ties, index order can differ from eager

## Ahead-Of-Time Inductor (AOTI)

- Speed up AOTInductor model loading on ROCm with pinned staging buffers

- Cut AOTInductor and C++ wrapper peak memory and kernel time: free unused fallback outputs early, prefer shared memory for large Triton kernels, build GEMM TMA descriptors on the host
  <!-- REVIEW: #202712 cites only TLX templates; confirm OSS templates benefit -->

## Export

- Speed up `torch.export.export` with many `no_grad` or `autocast` blocks, and `torch.export.load` with many symbolic shapes

## AOTDispatcher

- Reduce per-call overhead of compiled functions whose inputs require grad

## Composability

- Speed up `FakeTensorMode` for custom ops and for dispatch cache hits under dynamic shapes

## Quantization

- Speed up CPU quantized `embedding_bag` by caching FBGEMM kernels
- Avoid full-size temporaries in observers, embedding losses and `torch.distributions`

## Foreach

- Enable the foreach fast path on CUDA `_foreach_add` and `_foreach_sub` for `float32` lists mixed with `float16` or `bfloat16` lists

## C++ Frontend

- Skip the dispatcher in stable `zero_`, `copy_`, `clone`, `new_empty` and `new_zeros`

## Release Engineering

- Build macOS wheels with oneDNN on Accelerate instead of NNPACK: CPU convolutions are about 2.6x and LSTMs up to 2x faster on Apple silicon

## CUDA

- Speed up CUDA permute copies and strided copies with a contiguous inner dimension

- Speed up `index_copy` and `scatter`, plus `gather`, scans and `layer_norm`/`rms_norm` on short rows

- Speed up the `torch._assert_async` kernel used by compiled graphs

- Ship precompiled Triton kernels for outer-product `bmm` on Hopper and Blackwell
  <!-- REVIEW: Confirm they ship in CUDA wheels. -->

- Reduce `scatter_add` CPU overhead when CuTeDSL is installed

- Avoid stalling other GPUs' pinned-memory work while emptying the pinned cache

## cuDNN

- Reduce cuDNN SDPA backward memory for nested and variable-length inputs such as `varlen_attn`

## CPU (AArch64)

- Speed up vectorized `float64` kernels on AArch64 with SVE FMA and NEON `int64` conversions

## MPS

- Move more MPS ops to native Metal kernels, including SDPA, normalization, `LSTM` and FFTs
- Speed up MPS SDPA, elementwise, reduction, `bincount` and linalg kernels, and fix slowdowns in upsampling, `Adam` and `softmax`

## ROCm

- Speed up `torch.topk`, `kthvalue`, `median` and `nanmedian`, and extend the gfx950 FlyDSL `topk` kernels

- Speed up `cumsum`/`cumprod` on gfx950 and gfx1250, `index_add_` with duplicate indices, and `torch.stft`

- Speed up elementwise kernels on tensor tails

- Reduce CK flash-attention backward memory at long sequences

- On ROCm, `torch.nn.functional.grouped_mm` now picks CK-Tile or the default hipBLASLt backend per call with a shape heuristic when `ROCM_ALLOW_GROUP_GEMM_CK_TILE` is unset (about 11% faster for fp16/bf16 on MI355X); `1` always uses CK-Tile and `0` never does, so set `ROCM_ALLOW_GROUP_GEMM_CK_TILE=0` to restore the 2.15 default. CK-Tile is now tried before the older CK backend, so `ROCM_ALLOW_GROUP_GEMM_CK=1` users who want CK for every shape must also set `ROCM_ALLOW_GROUP_GEMM_CK_TILE=0`; env var semantics are from the merged diff, not run on ROCm
  <!-- REVIEW: ROCm-only grouped GEMM backend selection; was drafted as bc breaking in linalg_frontend with a REVIEW asking bc breaking vs performance, and performance fits since the 2.15 default stays one env var away -->

## XPU

- Speed up FFT, LayerNorm, BatchNorm, reductions, foreach ops and RNG
- Reduce Inductor static launcher host overhead and submit kernels without events
- Add persistent and non-persistent BF16/FP16 Triton `mm` templates as Inductor GEMM autotuning candidates on XPU, targeting large-M prefill and small-M decode

## Complex Frontend

- Speed up complex code compiled with `torch._functorch.config.enable_complex_wrapper`, such as complex rotary embeddings: Inductor now generates kernels for `view_as_complex`, `torch.complex` and `torch.polar` on real inputs instead of falling back to ATen for them (up to 2.7x faster on a RoPE benchmark)

## Sparse Frontend

- Speed up sparse CSR and CSC matrix products with dense matrices on CPU builds without MKL, such as Linux aarch64 and macOS

# Security

## Python Frontend

- Fix an integer overflow that let a crafted file bypass the storage file reader's size check
- Block the `traceback` and `linecache` modules in the `weights_only` unpickler, closing an arbitrary file read through `torch.load(weights_only=True)`; allowlist entries from blocklisted modules are now ignored

## Inductor

- Parse compiler bisector state files with `ast.literal_eval` instead of `eval`, so a state file can no longer execute code
  <!-- REVIEW: Hardening with no known exploit; security or improvements? -->

## Mobile

- Bounds-check operator indices when loading lite interpreter models

# Developers

## JIT

- Support building NNC against LLVM 24, keeping FMA fusion

## Distributed

- Update bundled NCCL EP to v0.2; disable `USE_NCCL_EP` without an sm_90+ target

## Distributed (c10d)

- Build NCCL EP for token-switch dispatch from `nccl-extensions` instead of nccl4py
- Reimplement the `fake` backend in Python (removing C++ `c10d::FakeProcessGroup`); `init_process_group("fake")` works without importing the testing module, and collectives return `Work` instead of `FakeWork`

## Distributed FSDP2

- Fix building the chunk-cat CUDA kernel with ROCm 6.2.1's clang

## Profiler

- Remove the no-op `adjust_profiler_step` argument of `_ExperimentalConfig` (now a `TypeError`). Later arguments move up one position, so pass them by keyword. Pickles from 2.15 no longer load
- Deprecate `_ExtraFields_TorchOp.allow_tf32_cublas` (removal in 2.18); it now reports the setting from the start of the session. Use `torch.backends.cuda.matmul.fp32_precision` instead

## Inductor

- Let out-of-tree backends use the static Triton launcher, GPU autotuning benchmarks and custom driver setup
- Document post-grad FX pass invariants
- Add the `InductorChoices.multi_template_fusion_decision` hook
- Fix `TemplateBuffer.build_multi_outputs` for external template backends such as Helion
- Rename Inductor's Z tiling axis to `z0_` and `ZBLOCK` to `Z0_BLOCK`; out-of-tree backends must update `size_hints["z"]`, `znumel` and `ZBLOCK` references

## Ahead-Of-Time Inductor (AOTI)

- Let out-of-tree backends reuse AOTInductor and `cpp_wrapper` codegen: generic PrivateUse1 headers, `DeviceOpOverrides.get_aten_c_shim_ops()`, and a device-agnostic MPS wrapper

## Composability

- `FakeTensorConverter.from_meta_and_device` now raises `AssertionError` for a tensor that is already fake

## Quantization

- Mark QNNPACK AArch64 assembly kernels BTI-compatible

## C++ Frontend

- Give `torch::headeronly` APIs hidden visibility

## Build Frontend

- Build NCCL EP by default with CUDA and NCCL; set `USE_NCCL_EP=OFF` to opt out
  <!-- REVIEW: does the NCCL EP feature need a distributed entry? -->

- Fail CMake configuration on Python 3.10 with `Python < 3.11 is no longer supported by PyTorch`
  <!-- REVIEW: group with #202271 (skip worksheet)? -->

- Fix `import torch` in editable installs whose checkout holds stale build artifacts

- Add the `LLVM_BOLT_PROFILES_DIR` option and profile match reporting for BOLT builds

- Support offline NNPACK builds via `PYTHON_SIX_SOURCE_DIR`

- Remove the CMake mobile build path (`INTERN_BUILD_MOBILE`)

## Release Engineering

- Require scikit-build-core 1.1.1; editable installs keep build artifacts in `build/install/<wheel tag>/` instead of re-zipping a wheel
- Let environment variables override `-D`, `pyproject.toml` and the CMake cache for every build option, including `BLAS` and `TORCH_CUDA_ARCH_LIST`
- Build oneDNN by default (`USE_MKLDNN=ON`) on all AArch64 CPUs, including Apple silicon
- Remove the `TH_BINARY_BUILD` environment variable from wheel builds
- Make downstream Linux wheel builds customizable via `repair_wheel.py` hooks and explicit `USE_MKLDNN`/`BLAS` settings, and keep their Triton dependency
- Move the Kineto sources from `third_party/kineto` into `torch/csrc/profiler/kineto`

## CUDA

- Invalidate cached CuTeDSL kernels when `torch/_native/ops` sources change

## CPU (x86)

- Fix AVX2 `Vectorized<Half/BFloat16>::zero_mask()`

## CPU (AArch64)

- Add `VecBool<T>`: on SVE, `Vectorized` comparisons now return an `svbool_t` predicate instead of a mask
  <!-- REVIEW: Do out-of-tree SVE kernels need a migration note? -->

## ROCm

- Add the `TORCH_CK_GEMM_ARCH_LIST` and `USE_ROCM_CK_SDPA_GFX11` build options
- Keep a HIP compiler set before `find_package(Torch)`
- Fix ROCm source builds on Windows, ppc64le, TheRock and mixed `PYTORCH_ROCM_ARCH` lists

## XPU

- Add `c10::xpu::register_host_memory` and `unregister_host_memory` to pin and unpin existing host memory
- Add `c10::xpu::memcpy_and_sync`
- Require the oneAPI DPC++/C++ Compiler 2026.1.1 or newer to build with XPU support
- Silence IPC deprecation warnings when building with oneAPI 2026.2
- Upgrade oneDNN to v3.14
- Build and test XPU with Intel oneAPI Deep Learning Essentials 2026.2 and Intel OMIX 0.5, up from 2026.1 and 0.4.1
- Remove the unused `torch::sycl` CMake target; use `torch::xpurt`

## Accelerator

- Let out-of-tree backends implement IPC events in `c10::Event`, configure `@modules` tests, and skip tests with `PYTORCH_TEST_EXCLUDE_HW_CLASSIFICATION`; add a guide to reusing PyTorch's tests for these backends

## Mobile

- Remove unused and mobile-only CMake options, e.g. `BUILD_LITE_INTERPRETER` and `USE_VULKAN`
