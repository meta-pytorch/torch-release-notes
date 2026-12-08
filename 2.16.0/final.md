# PyTorch 2.16.0 Release Notes

- [Highlights](#highlights)
- [Backwards Incompatible Changes](#backwards-incompatible-changes)
- [Deprecations](#deprecations)
- [New Features](#new-features)
- [Improvements](#improvements)
- [Bug fixes](#bug-fixes)
- [Performance](#performance)
- [Documentation](#documentation)
- [Security](#security)
- [Developers](#developers)

# Highlights

> **AI-generated proposal.** Drafted from this release's New Features and BC-breaking entries and a pre-cut release blog draft; replace it with the release blog's highlights before publishing.

- **Deprecated TorchScript frontend APIs are removed:** `torch.jit.script`, `trace`, `load`, `save`, `freeze` and related APIs, and `torch.load` of TorchScript archives, now raise errors; migrate to `torch.export` and `torch.compile` ([#203621](https://github.com/pytorch/pytorch/pull/203621))
- **`torch.compiler.precompile` captures whole programs:** `DynamoTracer` is the default, so a capture can span graph breaks, shape-dependent branches and multiple calls, and serving can run with no compilation at all ([#198138](https://github.com/pytorch/pytorch/pull/198138), [#198217](https://github.com/pytorch/pytorch/pull/198217), [#198953](https://github.com/pytorch/pytorch/pull/198953))
- **Public functional collectives** in `torch.distributed.functional_collectives`, with autograd support and per-collective NCCL configuration; `torch.distributed.nn.functional` is deprecated ([#200479](https://github.com/pytorch/pytorch/pull/200479), [#194826](https://github.com/pytorch/pytorch/pull/194826), [#200480](https://github.com/pytorch/pytorch/pull/200480))
- **Encrypted distributed traffic:** TCPStore rendezvous can use TLS with certificates or TLS 1.3 pre-shared keys, and NCCL traffic can be encrypted with a pre-shared key ([#204159](https://github.com/pytorch/pytorch/pull/204159), [#204294](https://github.com/pytorch/pytorch/pull/204294), [#204291](https://github.com/pytorch/pytorch/pull/204291))
- **Process group backends written in Python** through the new public `dist.BackendBase`, and one-sided transports gain a Mooncake backend and multi-peer endpoints ([#200689](https://github.com/pytorch/pytorch/pull/200689), [#202780](https://github.com/pytorch/pytorch/pull/202780), [#202536](https://github.com/pytorch/pytorch/pull/202536))
- **CUDA graphs for AOTInductor models**, checked at compile time and run through `run_with_lazy_cuda_graphs`, plus AOTInductor, CUDA graph tree and FlexAttention support for out-of-tree accelerators ([#202229](https://github.com/pytorch/pytorch/pull/202229), [#202231](https://github.com/pytorch/pytorch/pull/202231), [#204396](https://github.com/pytorch/pytorch/pull/204396), [#194598](https://github.com/pytorch/pytorch/pull/194598))
- **Faster Apple Silicon** as attention, LSTM, FFT and normalization move to native Metal kernels ([#201745](https://github.com/pytorch/pytorch/pull/201745), [#201411](https://github.com/pytorch/pytorch/pull/201411))
- **Broader platform support:** CUDA 13.5 wheels alongside the default CUDA 13.2, ROCm 10.1 and 10.2 wheels, Windows CUDA wheels that use NVIDIA's PyPI runtime packages, and faster FSDP2 sharding on non-zero dimensions ([#204391](https://github.com/pytorch/pytorch/pull/204391), [#196753](https://github.com/pytorch/pytorch/pull/196753), [#194056](https://github.com/pytorch/pytorch/pull/194056), [#197204](https://github.com/pytorch/pytorch/pull/197204))

For more details about these highlighted features, you can look at the release blogpost. Below are the full release notes for this release.

# Backwards Incompatible Changes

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

### Selective activation checkpointing (SAC) under a `saved_tensors_hooks` context such as `save_on_cpu` now raises unless `torch.utils.checkpoint.checkpoint` gets `respect_saved_tensors_hooks` ([#200627](https://github.com/pytorch/pytorch/pull/200627))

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

## Distributed

### `torch.ops.symm_mem.fused_all_gather_scaled_matmul` and `fused_scaled_matmul_reduce_scatter` now take a scaling type and swizzle type after each scale, and drop `result_scales`/`result_scale` ([#205965](https://github.com/pytorch/pytorch/pull/205965), [#205967](https://github.com/pytorch/pytorch/pull/205967))

This lets them express block scaling such as MXFP8. Old-style calls fail with `Expected a value of type 'int' for argument 'scaling_type_a'`; pass `torch.nn.functional.ScalingType`/`SwizzleType` values. Async-TP fusion in `torch.compile` now leaves unsupported `_scaled_mm` calls unfused.

Version 2.15:
```python
fused_all_gather_scaled_matmul(A, [B], A_scale, [B_scale], dim, group, result_scales=[None], ...)
```

Version 2.16:
```python
tw, ns = ScalingType.TensorWise.value, SwizzleType.NO_SWIZZLE.value
fused_all_gather_scaled_matmul(A, [B], A_scale, tw, ns, [B_scale], tw, ns, dim, group, ...)
```
<!-- REVIEW: authors call these ops private, but 2.16 documents them as experimental; confirm bc breaking. Checked on CPU only. -->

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
<!-- REVIEW: not run on CUDA; the error text is from the 2.16 RC CPU build -->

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
<!-- REVIEW: the nccl shutdown/reconfigure change was not run (needs GPUs) -->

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

## Profiler

### Each profiler session now decides for itself whether to trace the GPU ([#202625](https://github.com/pytorch/pytorch/pull/202625))

Previously the first session decided for all later ones, so a CPU-only first session left later GPU sessions with no device events. CPU-only sessions now never record device runtime or driver events, so filters such as `{ProfilerActivity.CPU: ["CUDA_RUNTIME"]}` return nothing; add `ProfilerActivity.CUDA` (or `XPU`). `toggle_collection_dynamic` no longer starts device tracing in a CPU-only or stopped session.

Version 2.15:
```python
with profile(activities=[ProfilerActivity.CPU]):
    model(x)  # CUDA runtime events if an earlier session traced CUDA
```

Version 2.16:
```python
with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]):
    model(x)  # CUDA runtime events
```
<!-- REVIEW: Not run (needs a GPU); confirm the symptoms. -->

### `export_chrome_trace` now raises when it cannot write, and keeps the trace for a retry ([#203080](https://github.com/pytorch/pytorch/pull/203080))

Previously a failed export only logged `Failed to open '...'`, and a retry raised `RuntimeError: Trace is already saved.` It now raises `RuntimeError: Failed to save trace to '<path>': <reason>`. Compressed exports still raise `OSError`, but no longer consume the trace. Create the directory first or catch the error.

Version 2.15:
```python
>>> prof.export_chrome_trace("/nonexistent_dir/trace.json")
>>> prof.export_chrome_trace("trace.json")
RuntimeError: Trace is already saved.
```

Version 2.16:
```python
>>> prof.export_chrome_trace("/nonexistent_dir/trace.json")
RuntimeError: Failed to save trace to '/nonexistent_dir/trace.json': No such file or directory
```

### Cuspy (`torch.profiler.CuspyConfig`) now requires a PyTorch build with CUDA 13.5 or newer and libcupti 13.5 or newer ([#203609](https://github.com/pytorch/pytorch/pull/203609))

In 2.15 Cuspy checked only for libcupti 13.3+, which a newer `cupti-python` wheel could satisfy on CUDA 13.2 builds, where Cuspy could hang. On the default CUDA 13.2 and the CUDA 13.4 wheels, starting a Cuspy profile now raises `RuntimeError: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2`, and an older libcupti raises `RuntimeError: Cuspy requires libcupti >= 130500; ...`. CUDA graph Python launch stacks (`annotation_config={"record_py_stacks": True}`) have the same requirement. Install the CUDA 13.5 wheels to keep using Cuspy.

Version 2.15:
```python
>>> from torch.profiler import profile, ProfilerActivity, ProfilerActivityConfig, CuspyConfig
>>> cfg = ProfilerActivityConfig(profiler_configs=[CuspyConfig()])
>>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cfg}]):
...     torch.ones(1024, device="cuda").sum()
# profiles on a CUDA 13.2 build with libcupti >= 13.3
```

Version 2.16:
```python
>>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cfg}]):
...     torch.ones(1024, device="cuda").sum()
RuntimeError: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2
```
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu135
```
<!-- REVIEW: Cuspy profiler API floor change labeled releng; example not run (needs a CUDA GPU), error text from torch/profiler/_cuspy/core.py on release/2.16; confirm it surfaces at profile start -->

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

### Remove pre-C++20 `c10` shims and unused includes, and move the accumulate-type traits ([#203204](https://github.com/pytorch/pytorch/pull/203204), [#204480](https://github.com/pytorch/pytorch/pull/204480), [#204637](https://github.com/pytorch/pytorch/pull/204637), [#200676](https://github.com/pytorch/pytorch/pull/200676), [#206316](https://github.com/pytorch/pytorch/pull/206316), [#195021](https://github.com/pytorch/pytorch/pull/195021), [#199203](https://github.com/pytorch/pytorch/pull/199203))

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

### Each `GeneratorImpl` now owns its Python `torch.Generator` wrapper, and `set_pyobj()` is removed ([#205951](https://github.com/pytorch/pytorch/pull/205951))

A generator passed through C++ returns to Python as the same object, keeping its subclass and attributes. Calling `set_pyobj()` fails with `error: ... has no member named 'set_pyobj'`; clear the wrapper slot instead.

Version 2.15:
```cpp
gen.set_pyobj(nullptr);
```

Version 2.16:
```cpp
auto* slot = gen.unsafeGetGeneratorImpl()->pyobj_slot();
if (slot->load_pyobj() == self) slot->clear();
```
<!-- REVIEW: the 2.16 code compiles but was not run in a real dealloc. -->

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

## Release Engineering

### Windows CUDA wheels now load the CUDA runtime libraries from NVIDIA's PyPI packages instead of bundling them ([#194056](https://github.com/pytorch/pytorch/pull/194056), [#202589](https://github.com/pytorch/pytorch/pull/202589))

The wheels no longer ship CUDA DLLs in `torch\lib`. Like the Linux wheels, they depend on `cuda-toolkit`, `cuda-pathfinder`, `nvidia-cudnn-cu13` and `nvidia-cusparselt-cu13`, which `pip install` adds. Installs that skip dependencies (`--no-deps`, a copied `torch` wheel) warn `cuda-pathfinder is unable to find <lib> lib in the current python environment or sys PATH variable`; install the packages too.

Version 2.15:
```bash
pip install --no-deps torch-2.15.0-cp312-cp312-win_amd64.whl  # CUDA DLLs bundled
```

Version 2.16:
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu132  # adds the NVIDIA packages
```
<!-- REVIEW: Not run (needs Windows with a GPU). Confirm download.pytorch.org serves the Windows nvidia-*/cuda-toolkit packages. -->

### ROCm wheels are built for ROCm 10.1 and 10.2; ROCm 7.14 and 10.0 wheels are no longer published ([#196753](https://github.com/pytorch/pytorch/pull/196753), [#200409](https://github.com/pytorch/pytorch/pull/200409), [#201967](https://github.com/pytorch/pytorch/pull/201967))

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

### Rename the XPU device property `..._tensor_float32` to `..._tf32` ([#202189](https://github.com/pytorch/pytorch/pull/202189))

The old name queried a nonexistent OpenCL extension and was always `False`; the new one reports real tf32 DPAS support, also in `get_device_capability()`. The old name raises `AttributeError`.

```python
>>> p = torch.xpu.get_device_properties(0)
>>> p.has_subgroup_matrix_multiply_accumulate_tensor_float32  # 2.15
False
>>> p.has_subgroup_matrix_multiply_accumulate_tf32  # 2.16
True
```
<!-- REVIEW: Not run (needs an XPU device). -->

## JIT

### Remove the deprecated `torch.jit` frontend APIs `script`, `script_method`, `interface`, `trace`, `trace_module`, `load`, `save`, `freeze`, `optimize_for_inference`, `set_fusion_strategy`, `fork` and `wait`, and TorchScript loading in `torch.load` ([#203621](https://github.com/pytorch/pytorch/pull/203621))

Calling them raises `AttributeError: module 'torch.jit' has no attribute '<name>'`. `torch.load` raises the `RuntimeError` below for every TorchScript archive, including those from C++ `torch::save`; tensor and `state_dict` checkpoints still load. `ScriptModule`, `CompilationUnit`, `ignore`, `unused`, `is_scripting`, `is_tracing` and C++ `torch::jit::load` remain. Migrate models to `torch.export`, pass C++ tensors to Python with `torch::pickle_save`, or load old archives with PyTorch 2.15.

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

## Sparse Frontend

### Sparse compressed `out=` tensors with non-contiguous `values()` are now written through the view, and a result with a different nnz raises ([#203228](https://github.com/pytorch/pytorch/pull/203228))

This affects CSR, CSC, BSR and BSC `out=` in `torch.add`, `mm`, `addmm`, `mul` and `torch.sparse.sampled_addmm`, plus `add_`, `mul_` and `resize_`. Before, they wrote wrong values or replaced the view. To migrate, pass an `out=` with contiguous values, e.g. `out.clone()`.

Version 2.15:
```python
>>> torch.add(a, c, out=out)  # out.values() non-contiguous, nnz differs
# succeeds and replaces out's values
```

Version 2.16:
```python
>>> torch.add(a, c, out=out)
RuntimeError: resizing the non-contiguous values of a sparse compressed tensor from size [2] to [4] is not supported: ...
```

### Sparse-dense matrix products now honor `torch.use_deterministic_algorithms(True)`: CUDA uses slower deterministic cuSPARSE algorithms and ROCm raises ([#202968](https://github.com/pytorch/pytorch/pull/202968))

This covers `mm`, `addmm`, `matmul`, `mv`, `addmv`, `bmm`, `baddbmm`, `hspmm` and `torch.sparse.mm` with COO, CSR or CSC operands. ROCm has no deterministic SpMM, so it raises `... does not have a deterministic implementation`. Pass `warn_only=True` to warn instead.

Version 2.15 (ROCm):
```python
>>> torch.mm(sparse_csr, dense)  # deterministic mode on: runs
```

Version 2.16 (ROCm):
```python
>>> torch.mm(sparse_csr, dense)
RuntimeError: addmm_out_sparse_compressed_cuda does not have a deterministic implementation, ...
```
<!-- REVIEW: not run; needs ROCm -->

# Deprecations

## Optimizer

### `Optimizer.load_state_dict` will stop casting optimizer state to the parameter dtype ([#201779](https://github.com/pytorch/pytorch/pull/201779))

A future release will keep the saved dtype of state such as `exp_avg`. Now `load_state_dict` emits `FutureWarning: Optimizer.load_state_dict currently casts non-step state tensors to the parameter dtype ...` when they differ. Use `torch.optim.preserve_state_dtype_on_load()` to opt in now, or `preserve_state_dtype_on_load(False)` to keep casting without the warning.

Version 2.15:
```python
opt.load_state_dict(sd)  # fp32 state cast to bf16
```

Version 2.16:
```python
opt.load_state_dict(sd)  # same, plus FutureWarning
with torch.optim.preserve_state_dtype_on_load():
    opt.load_state_dict(sd)  # state stays fp32
```

## Distributed (c10d)

### Deprecate `torch.distributed.nn.functional` in favor of `torch.distributed.functional_collectives` ([#200480](https://github.com/pytorch/pytorch/pull/200480))

`gather`, `scatter`, `reduce`, `all_to_all` and `_all_gather_base` now warn, as the module's other functions already did. The replacement supports autograd and `torch.compile`; for `gather`, `scatter` and `reduce` the warning names the closest equivalent.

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

### MAGMA is no longer used on CUDA for `torch.linalg.lu_factor(..., pivot=False)` and `torch.linalg.ldl_factor(..., hermitian=True)`, completing its deprecation for CUDA linear algebra ([#195439](https://github.com/pytorch/pytorch/pull/195439), [#201844](https://github.com/pytorch/pytorch/pull/201844), [#201048](https://github.com/pytorch/pytorch/pull/201048))

This affects only `torch.backends.cuda.preferred_linalg_library("magma")`: both ops now use faster cuSOLVER or built-in kernels, and `lu_factor` warns `MAGMA, as a linear algebra backend, is deprecated`. Use the default backend.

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

### `with_modules=False` now warns in `torch.profiler.profile` and `torch.autograd.profiler.profile` ([#202437](https://github.com/pytorch/pytorch/pull/202437))

`with_modules` was deprecated in 2.15, but only `True` warned. Any value now emits `FutureWarning: with_modules is deprecated and will be removed in a future release; stop passing it.` Remove it; `with_stack=True` records `nn.Module` events in eager mode.

Version 2.15:
```python
with torch.profiler.profile(with_modules=False):  # no warning
```

Version 2.16:
```python
with torch.profiler.profile():  # passing with_modules warns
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

# New Features

## Python Frontend

- Support `torch.Event(..., interprocess=True)`, including on CUDA, and passing events between processes with `torch.multiprocessing` ([#193090](https://github.com/pytorch/pytorch/pull/193090), [#193178](https://github.com/pytorch/pytorch/pull/193178), [#193132](https://github.com/pytorch/pytorch/pull/193132))

## torch.nn

- Add `mode="inter-area"` to `F.interpolate` on CPU, matching OpenCV's `INTER_AREA` resize ([#205844](https://github.com/pytorch/pytorch/pull/205844))

## Autograd

- Add `disallow_implicit_grad_accumulation=True` to `Tensor.backward`, `torch.autograd.backward` and `torch.autograd.grad` to raise, naming the tensor and node, where autograd would silently sum gradients ([#203413](https://github.com/pytorch/pytorch/pull/203413))

## Distributed

- Support MXFP8 block scaling in the fused async-TP ops `fused_all_gather_scaled_matmul` and `fused_scaled_matmul_reduce_scatter` ([#205970](https://github.com/pytorch/pytorch/pull/205970))
- Add `torch.distributed.BackendBase` for writing c10d backends in Python, and document custom backends ([#200689](https://github.com/pytorch/pytorch/pull/200689))

## Distributed (c10d)

- Add per-collective NCCL configuration: `nccl` and `nccl-lazy` collectives take a `config` argument (NCCL 2.31+ with nccl4py 0.5.0+, or RCCL 2.31+ on ROCm), also under functional collectives and `torch.compile` ([#194826](https://github.com/pytorch/pytorch/pull/194826), [#199224](https://github.com/pytorch/pytorch/pull/199224), [#202250](https://github.com/pytorch/pytorch/pull/202250))
- Add the public `torch.distributed.functional_collectives` module ([#200479](https://github.com/pytorch/pytorch/pull/200479))
- Add opt-in TLS to `TCPStore`, with certificates or TLS 1.3 pre-shared keys, and NCCL socket encryption via `ProcessGroupNCCL.Options.encryption_psk` ([#204159](https://github.com/pytorch/pytorch/pull/204159), [#204294](https://github.com/pytorch/pytorch/pull/204294), [#204291](https://github.com/pytorch/pytorch/pull/204291))
- Add a Mooncake backend, peer notifications, buffer slicing and multi-peer endpoints to the experimental `torch.distributed._transport` API ([#202780](https://github.com/pytorch/pytorch/pull/202780), [#204136](https://github.com/pytorch/pytorch/pull/204136), [#204249](https://github.com/pytorch/pytorch/pull/204249), [#202535](https://github.com/pytorch/pytorch/pull/202535), [#202536](https://github.com/pytorch/pytorch/pull/202536), [#203461](https://github.com/pytorch/pytorch/pull/203461))
- Support `NCCLSymmetricMemory` on ROCm (RCCL 2.30.4+) ([#192524](https://github.com/pytorch/pytorch/pull/192524))

## Distributed FSDP2

- Add `FSDPModule.set_custom_all_reduce()` to replace the HSDP or `replicate()` gradient all-reduce ([#203312](https://github.com/pytorch/pytorch/pull/203312))
- Add `FSDPModule.set_unshard_in_current_stream()` to issue all-gathers on the current stream ([#202343](https://github.com/pytorch/pytorch/pull/202343))
- Add experimental native collective copies for faster `Shard(1)`/`Shard(2)` parameters via `torch.distributed.fsdp.experimental` ([#197701](https://github.com/pytorch/pytorch/pull/197701))

## Profiler

- Export Zstandard-compressed Chrome traces by passing a `.zst` path to `export_chrome_trace`; it is faster than gzip and needs `zstandard` or `pyzstd` ([#200614](https://github.com/pytorch/pytorch/pull/200614))

## FX

- Add `torch.fx.Tracer.wrap_aliases` (default `False`) to also leaf `torch.fx.wrap` functions where they are imported with `from ... import` or aliased ([#203608](https://github.com/pytorch/pytorch/pull/203608))

## Dynamo

- Extend the prototype `torch.compiler.precompile`: `DynamoTracer` captures graph breaks, recompiled variants and keyword arguments across calls, with `save()` checkpoints and a `summary()` coverage report. `no_compilation()` makes any compilation or autotuning in a serving process raise `PrecompileError`, and `load(..., allow_serve_time_compiles=True)` compiles calls the artifact does not cover ([#198138](https://github.com/pytorch/pytorch/pull/198138), [#198227](https://github.com/pytorch/pytorch/pull/198227), [#198942](https://github.com/pytorch/pytorch/pull/198942), [#200835](https://github.com/pytorch/pytorch/pull/200835))

## Inductor

- Add experimental FlyDSL FlexAttention forward and backward backends for ROCm gfx950, selected with `flex_attention(..., kernel_options={"BACKEND": "FLYDSL"})`; the default `"AUTO"` backend never picks them ([#194309](https://github.com/pytorch/pytorch/pull/194309), [#193854](https://github.com/pytorch/pytorch/pull/193854))

## Ahead-Of-Time Inductor (AOTI)

- Run AOTInductor models as CUDA graphs: compile with `inductor_configs={"aot_inductor.cudagraphs": True}`, then call `run_with_lazy_cuda_graphs` on the loaded model (also in C++ and the C API). Each new input shape runs eagerly once, then is captured and replayed; models unsafe to capture fail to compile with the reason ([#202227](https://github.com/pytorch/pytorch/pull/202227), [#202228](https://github.com/pytorch/pytorch/pull/202228), [#202229](https://github.com/pytorch/pytorch/pull/202229), [#202231](https://github.com/pytorch/pytorch/pull/202231), [#203116](https://github.com/pytorch/pytorch/pull/203116))
- Load and run AOTInductor packages on PrivateUse1 (out-of-tree) devices ([#204396](https://github.com/pytorch/pytorch/pull/204396))

## Composability

- Add an experimental C++ `FakeTensorMode`: with `CPP_FAKETENSOR=1`, `FakeTensorMode()` returns `torch._subclasses.fake_tensor.CppFakeTensorMode`, which `torch.compile`, `make_fx`, AOTAutograd and `torch.export` can trace with ([#203092](https://github.com/pytorch/pytorch/pull/203092), [#203093](https://github.com/pytorch/pytorch/pull/203093), [#203664](https://github.com/pytorch/pytorch/pull/203664), [#203666](https://github.com/pytorch/pytorch/pull/203666), [#203853](https://github.com/pytorch/pytorch/pull/203853), [#203957](https://github.com/pytorch/pytorch/pull/203957), [#204464](https://github.com/pytorch/pytorch/pull/204464), [#204492](https://github.com/pytorch/pytorch/pull/204492), [#204658](https://github.com/pytorch/pytorch/pull/204658), [#204659](https://github.com/pytorch/pytorch/pull/204659), [#204693](https://github.com/pytorch/pytorch/pull/204693), [#204694](https://github.com/pytorch/pytorch/pull/204694), [#204695](https://github.com/pytorch/pytorch/pull/204695), [#204719](https://github.com/pytorch/pytorch/pull/204719), [#204720](https://github.com/pytorch/pytorch/pull/204720), [#204730](https://github.com/pytorch/pytorch/pull/204730), [#204813](https://github.com/pytorch/pytorch/pull/204813), [#204814](https://github.com/pytorch/pytorch/pull/204814), [#204892](https://github.com/pytorch/pytorch/pull/204892), [#204897](https://github.com/pytorch/pytorch/pull/204897), [#204902](https://github.com/pytorch/pytorch/pull/204902), [#204903](https://github.com/pytorch/pytorch/pull/204903), [#204904](https://github.com/pytorch/pytorch/pull/204904), [#204905](https://github.com/pytorch/pytorch/pull/204905), [#204906](https://github.com/pytorch/pytorch/pull/204906), [#204937](https://github.com/pytorch/pytorch/pull/204937), [#204938](https://github.com/pytorch/pytorch/pull/204938), [#204939](https://github.com/pytorch/pytorch/pull/204939), [#204940](https://github.com/pytorch/pytorch/pull/204940), [#204946](https://github.com/pytorch/pytorch/pull/204946), [#204979](https://github.com/pytorch/pytorch/pull/204979), [#205160](https://github.com/pytorch/pytorch/pull/205160), [#205161](https://github.com/pytorch/pytorch/pull/205161))
  <!-- REVIEW: opt-in and unfinished; announce in 2.16 or keep in not user facing? -->

## Quantization

- Add the `torch.float8_e5m3fnu` dtype (NVIDIA UE5M3 block scales) on CPU and CUDA, without arithmetic ([#201269](https://github.com/pytorch/pytorch/pull/201269))
- Add `torch.nn.functional.quantize_tensor` and `quantize_tensor_dual` for MXFP8 quantization ([#199022](https://github.com/pytorch/pytorch/pull/199022))
- Add `HistogramObserver(consider_full_range=True)` to keep the full range when it has lower error ([#201172](https://github.com/pytorch/pytorch/pull/201172))

## C++ Frontend

- Add 15 stable ABI ops, including `mm_out`, `flip`, `masked_select`, `slice`, `empty_strided`, `nonzero` and `roll` ([#197441](https://github.com/pytorch/pytorch/pull/197441), [#197594](https://github.com/pytorch/pytorch/pull/197594), [#198048](https://github.com/pytorch/pytorch/pull/198048), [#198263](https://github.com/pytorch/pytorch/pull/198263), [#205574](https://github.com/pytorch/pytorch/pull/205574), [#205765](https://github.com/pytorch/pytorch/pull/205765))
- Add `Tensor::is_conj()`, `is_neg()`, `is_inference()`, `torch::stable::InferenceMode` and `STABLE_TORCH_WARN(_ONCE)` to the stable ABI ([#203726](https://github.com/pytorch/pytorch/pull/203726), [#205395](https://github.com/pytorch/pytorch/pull/205395), [#200065](https://github.com/pytorch/pytorch/pull/200065))
- Add stable ABI `torch::stable::cpublas` (`brgemm` and others), `cpu::get_cpu_capability` and a CUDA BLAS handle shim ([#204470](https://github.com/pytorch/pytorch/pull/204470), [#206496](https://github.com/pytorch/pytorch/pull/206496), [#206529](https://github.com/pytorch/pytorch/pull/206529))
- Add stable ABI conversions between C++ values and Python objects, such as layouts, strings and generators ([#205952](https://github.com/pytorch/pytorch/pull/205952), [#205953](https://github.com/pytorch/pytorch/pull/205953), [#205954](https://github.com/pytorch/pytorch/pull/205954), [#205955](https://github.com/pytorch/pytorch/pull/205955), [#205956](https://github.com/pytorch/pytorch/pull/205956), [#205957](https://github.com/pytorch/pytorch/pull/205957), [#205958](https://github.com/pytorch/pytorch/pull/205958))
- Make `TransposeType`, `Math.h`/`zmath.h` functions and `HeaderOnlyArrayRef` printing header-only ([#204244](https://github.com/pytorch/pytorch/pull/204244), [#195038](https://github.com/pytorch/pytorch/pull/195038), [#200425](https://github.com/pytorch/pytorch/pull/200425))
- Add `torch::stable::add` to the stable ABI, available when targeting PyTorch 2.16 ([#196762](https://github.com/pytorch/pytorch/pull/196762))

## CUDA

- Add `MemPool.from_py_allocator` for Python allocator callbacks, and `torch.cuda.LocalizedAllocator` for one locality domain of a multi-domain GPU (`cuda.bindings` 13.4+) ([#199638](https://github.com/pytorch/pytorch/pull/199638), [#200427](https://github.com/pytorch/pytorch/pull/200427), [#199127](https://github.com/pytorch/pytorch/pull/199127), [#205928](https://github.com/pytorch/pytorch/pull/205928))
- Add `torch.cuda.execute_on_streams` to fork work across streams, including green-context ones, and join it ([#199128](https://github.com/pytorch/pytorch/pull/199128))
- Add `torch.cuda.HostMemPool` to route a thread's pinned host allocations to its own pool ([#200762](https://github.com/pytorch/pytorch/pull/200762))
- Add stream-ordered `GdsFile.load_storage_async`/`save_storage_async`; `load_storage`/`save_storage` now sync the current stream and return bytes moved ([#197571](https://github.com/pytorch/pytorch/pull/197571))
- Add Blackwell UE8M0 block scaling with packed MN x K4 scales to `torch.nn.functional.scaled_mm` ([#199528](https://github.com/pytorch/pytorch/pull/199528))
- Add `CUDAGraph.set_raw_cuda_graph_exec()` to install a user-instantiated executable graph ([#205608](https://github.com/pytorch/pytorch/pull/205608))

## cuDNN

- Add `torch.nn.attention.enable_cudnn_sdp_python()` to serve cuDNN SDPA from the `nvidia-cudnn-frontend` Python package (1.32.3+); unsupported cases use the built-in path ([#195981](https://github.com/pytorch/pytorch/pull/195981), [#205573](https://github.com/pytorch/pytorch/pull/205573))

## MPS

- Add `torch.linalg.eig`, `torch.linalg.eigvals` and `adaptive_avg_pool3d` on MPS ([#201244](https://github.com/pytorch/pytorch/pull/201244), [#201754](https://github.com/pytorch/pytorch/pull/201754))
- Support MXFP8 and NVFP4 in `scaled_mm` and add `scaled_grouped_mm` on MPS, with `float8_e8m0fnu` and `float4_e2m1fn_x2` dtypes ([#205758](https://github.com/pytorch/pytorch/pull/205758), [#205759](https://github.com/pytorch/pytorch/pull/205759), [#206066](https://github.com/pytorch/pytorch/pull/206066), [#206519](https://github.com/pytorch/pytorch/pull/206519), [#205690](https://github.com/pytorch/pytorch/pull/205690))

## ROCm

- Add an opt-in CK-Tile grouped GEMM backend for fp16 and bf16 `torch.nn.functional.grouped_mm` on ROCm, enabled with `ROCM_ALLOW_GROUP_GEMM_CK_TILE=1` and tuned for MI300X and MI355X ([#200307](https://github.com/pytorch/pytorch/pull/200307), [#200640](https://github.com/pytorch/pytorch/pull/200640))
- Add MX FP8/FP4 and NVFP4 `scaled_mm` on gfx1250. MX calls there require `SwizzleType.SWIZZLE_128` scales; unswizzled calls, which gave wrong results for K > 128, now fail ([#202192](https://github.com/pytorch/pytorch/pull/202192))

## XPU

- Support `scaled_dot_product_attention` training with oneDNN forward and backward kernels ([#162454](https://github.com/pytorch/pytorch/pull/162454))
- Add oneDNN-backed `F.grouped_mm` and `F.scaled_grouped_mm` for 2D x 3D inputs on Intel XPU ([#195427](https://github.com/pytorch/pytorch/pull/195427), [#195428](https://github.com/pytorch/pytorch/pull/195428))

# Improvements

## Python Frontend

- Support complex dtypes in `torch.arange` ([#194890](https://github.com/pytorch/pytorch/pull/194890))
- Explain why each overload rejected the call in "invalid combination of arguments" errors, and stop listing `xla` in unknown-device errors ([#202248](https://github.com/pytorch/pytorch/pull/202248), [#201458](https://github.com/pytorch/pytorch/pull/201458))
- Accept tensor `low` and `high` in the experimental stateless RNG `torch.func._random.uniform` ([#199790](https://github.com/pytorch/pytorch/pull/199790))
- Support N-D and broadcast batch dimensions in `FlopCounterMode`'s SDPA formulas ([#206682](https://github.com/pytorch/pytorch/pull/206682))

## torch.nn

- Add deterministic CUDA backward for 2-D bilinear `F.interpolate` and `CTCLoss` ([#197714](https://github.com/pytorch/pytorch/pull/197714), [#201617](https://github.com/pytorch/pytorch/pull/201617))

- Allow `flex_attention` on PrivateUse1 devices and 5-D `bicubic` `F.grid_sample` on XPU ([#201098](https://github.com/pytorch/pytorch/pull/201098), [#198623](https://github.com/pytorch/pytorch/pull/198623))

- Raise a device-mismatch error for convolution input and weights on different devices ([#200035](https://github.com/pytorch/pytorch/pull/200035))

- Accept a sequence of dims in the `F.normalize` type stub ([#200212](https://github.com/pytorch/pytorch/pull/200212))

- Add an optional `grad_logsumexp` input to `aten::_flash_attention_backward`, so a loss that uses the logsumexp returned by flash attention gets its gradient with the FA4 backend; FA2, FA3, ROCm and XPU raise `NotImplementedError` when it is set ([#206398](https://github.com/pytorch/pytorch/pull/206398))
  <!-- REVIEW: SDPA flash-attention op change, not AOTInductor; the op is private, so it may belong in not user facing unless a public API exposes it -->

## Optimizer

- Add a meta kernel for fused `AdamW` with a tensor `lr`, avoiding OOMs during DTensor sharding propagation ([#200362](https://github.com/pytorch/pytorch/pull/200362))

## Autograd

- Accept any `Mapping` of tensors, such as a `state_dict`, as `inputs` to `torch.autograd.grad` and `backward` ([#178500](https://github.com/pytorch/pytorch/pull/178500))
- Make `torch.utils.checkpoint` device-agnostic, so `privateuse1` backends work without patching it ([#196951](https://github.com/pytorch/pytorch/pull/196951))

## Distributed

- Add `loss_kwarg_mbs` (per-microbatch loss kwargs) to pipeline `step()`, and `register_post_metadata_inference_cleanup()` ([#200238](https://github.com/pytorch/pytorch/pull/200238), [#199884](https://github.com/pytorch/pytorch/pull/199884))
- Share FX graph cache entries and `fx_graph_runnable` repros across ranks under `compile_on_one_rank` ([#196153](https://github.com/pytorch/pytorch/pull/196153), [#196154](https://github.com/pytorch/pytorch/pull/196154))

## Distributed (c10d)

- Add autograd to functional `broadcast`, `reduce`, `gather` and `scatter`, and backward for `avg` and `product` reductions ([#200881](https://github.com/pytorch/pytorch/pull/200881), [#200882](https://github.com/pytorch/pytorch/pull/200882), [#200880](https://github.com/pytorch/pytorch/pull/200880))
- Reuse NVSHMEM teams, take `group_name` in NCCL symmetric memory ops, and add Triton `reduce` on ROCm ([#196349](https://github.com/pytorch/pytorch/pull/196349), [#199972](https://github.com/pytorch/pytorch/pull/199972), [#200202](https://github.com/pytorch/pytorch/pull/200202))
- Enable async tensor parallelism and UALink fabric-handle IPC on ROCm ([#177961](https://github.com/pytorch/pytorch/pull/177961), [#204073](https://github.com/pytorch/pytorch/pull/204073), [#202830](https://github.com/pytorch/pytorch/pull/202830))
- Add `NCCLConfig.nvls_host_mode`, `register_mem_pool` on `nccl-lazy`, and NCCL kernel metadata in CUDA graph traces ([#200335](https://github.com/pytorch/pytorch/pull/200335), [#201432](https://github.com/pytorch/pytorch/pull/201432), [#199221](https://github.com/pytorch/pytorch/pull/199221))
- Let Python `Work` subclasses override more methods and implement `get_future_result()` for Gloo and `fake`, and keep `Backend.Options` subclasses across `split_group` ([#200849](https://github.com/pytorch/pytorch/pull/200849), [#203541](https://github.com/pytorch/pytorch/pull/203541), [#203542](https://github.com/pytorch/pytorch/pull/203542), [#203540](https://github.com/pytorch/pytorch/pull/203540), [#202176](https://github.com/pytorch/pytorch/pull/202176))
- Fire process group hooks for `split_group`, `new_window` and `reconfigure`, and record Gloo in Flight Recorder ([#203543](https://github.com/pytorch/pytorch/pull/203543), [#203544](https://github.com/pytorch/pytorch/pull/203544), [#194421](https://github.com/pytorch/pytorch/pull/194421))
- Build the libuv `TCPStore` backend on Windows, where it is now the default ([#204260](https://github.com/pytorch/pytorch/pull/204260))
- Support `topk_weights` gradients in the experimental token-switch MoE dispatch ([#201642](https://github.com/pytorch/pytorch/pull/201642))

## Distributed Checkpointing

- Support compressed-tensors MXFP4 weights in `QuantizedHuggingFaceStorageReader` ([#201291](https://github.com/pytorch/pytorch/pull/201291))
- Report the exit code or signal of crashed async checkpoint processes ([#205932](https://github.com/pytorch/pytorch/pull/205932))

## DTensor

- Add a `dtype` argument to `torch.nn.utils.get_total_norm`, and fix `torch._foreach_norm(..., dtype=...)` on DTensors ([#194033](https://github.com/pytorch/pytorch/pull/194033))
- Support `Shard(0)` `GroupNorm` backward ([#200533](https://github.com/pytorch/pytorch/pull/200533))

## Distributed FSDP2

- Support uneven `Shard(i > 0)` parameters ([#203465](https://github.com/pytorch/pytorch/pull/203465))
- Add `FSDPModule.get_all_gather_copy_in_stream()` to order copies after CPU-offload transfers ([#205180](https://github.com/pytorch/pytorch/pull/205180))
- Register FSDP2 custom ops for all backends, such as MPS and PrivateUse1 ([#201854](https://github.com/pytorch/pytorch/pull/201854))
- Keep `grad_dtype` fixed so a compiled backward does not upcast low-precision gradients ([#200196](https://github.com/pytorch/pytorch/pull/200196))

## TorchElastic

- Make the elastic agent's exit-barrier timeout configurable (`--exit-barrier-timeout`) ([#195543](https://github.com/pytorch/pytorch/pull/195543))

- Assign rendezvous ranks in natural host order (`node2` before `node10`) ([#194186](https://github.com/pytorch/pytorch/pull/194186))
  <!-- REVIEW: changes rank assignment; consider bc breaking. -->

## Linear Algebra Frontend

- Add an `out=` variant of `torch._grouped_mm` so exported programs can use out variants ([#205129](https://github.com/pytorch/pytorch/pull/205129))
- Support `torch._weight_int4pack_mm` on ROCm RDNA3, RDNA4 and gfx1250, and speed it up on CDNA ([#201248](https://github.com/pytorch/pytorch/pull/201248))

## Profiler

- Add `XPU_SYNC` events and overhead API ids to XPU traces, and limit `XPU_DRIVER` to launches and memory ops ([#200960](https://github.com/pytorch/pytorch/pull/200960), [#202384](https://github.com/pytorch/pytorch/pull/202384), [#204080](https://github.com/pytorch/pytorch/pull/204080))

- Report ROCm fill and copy kernels as `gpu_memset`/`gpu_memcpy`, and take kernel dimensions from dispatch records ([#200296](https://github.com/pytorch/pytorch/pull/200296))
  <!-- REVIEW: Renames ROCm fill/copy events in `key_averages()`; bc breaking? Needs ROCm. -->

- Read CUDA event graph node IDs from CUPTI 13.5 in Cuspy ([#206322](https://github.com/pytorch/pytorch/pull/206322))

## FX

- Preserve `torch.fx.traceback.annotate` across graph breaks under `torch.compile`, recompiling per annotation value ([#198959](https://github.com/pytorch/pytorch/pull/198959), [#199954](https://github.com/pytorch/pytorch/pull/199954))

- Support runtime assertions in Inductor's FX wrapper backend ([#199949](https://github.com/pytorch/pytorch/pull/199949))

- Make the deprecated `guard_size_oblivious` a thin wrapper over `guard_or_false`/`guard_or_true` and remove the remaining size-oblivious reasoning from symbolic shapes (the `size_oblivious` arguments of `ShapeEnv` methods, `ShapeEnv.size_like`); `torch._check_is_size` is now equivalent to `torch._check(i >= 0)` ([#205790](https://github.com/pytorch/pytorch/pull/205790))
  <!-- REVIEW: symbolic shapes change in torch.fx.experimental.symbolic_shapes, labeled jit only by mistake; `guard_size_oblivious` already raised the same FutureWarning in 2.15 (verified), but its answers change, so the owner may want bc breaking -->

## Dynamo

- Capture more models with `torch.compiler.precompile`, including graph breaks in callees, `exec`-generated code, `autograd.Function`, custom ops and DDP; run misses in eager-fallback frames eagerly; accept `mode=`/`options=` in `capture()` ([#198523](https://github.com/pytorch/pytorch/pull/198523), [#198777](https://github.com/pytorch/pytorch/pull/198777), [#198778](https://github.com/pytorch/pytorch/pull/198778), [#198779](https://github.com/pytorch/pytorch/pull/198779), [#198780](https://github.com/pytorch/pytorch/pull/198780), [#198810](https://github.com/pytorch/pytorch/pull/198810), [#200821](https://github.com/pytorch/pytorch/pull/200821), [#198781](https://github.com/pytorch/pytorch/pull/198781), [#198782](https://github.com/pytorch/pytorch/pull/198782), [#198783](https://github.com/pytorch/pytorch/pull/198783), [#198785](https://github.com/pytorch/pytorch/pull/198785), [#198786](https://github.com/pytorch/pytorch/pull/198786), [#198787](https://github.com/pytorch/pytorch/pull/198787), [#199152](https://github.com/pytorch/pytorch/pull/199152), [#200836](https://github.com/pytorch/pytorch/pull/200836), [#201319](https://github.com/pytorch/pytorch/pull/201319), [#201315](https://github.com/pytorch/pytorch/pull/201315), [#201314](https://github.com/pytorch/pytorch/pull/201314), [#201940](https://github.com/pytorch/pytorch/pull/201940))

- Ship compiled and user Triton kernels with their autotuning results in precompile artifacts, warn at capture about custom ops a fresh process may not register, make capture errors consistent across tracers, and type `Capture` calls ([#198953](https://github.com/pytorch/pytorch/pull/198953), [#198789](https://github.com/pytorch/pytorch/pull/198789), [#199153](https://github.com/pytorch/pytorch/pull/199153), [#199154](https://github.com/pytorch/pytorch/pull/199154), [#201003](https://github.com/pytorch/pytorch/pull/201003), [#201000](https://github.com/pytorch/pytorch/pull/201000), [#202259](https://github.com/pytorch/pytorch/pull/202259), [#198423](https://github.com/pytorch/pytorch/pull/198423), [#198529](https://github.com/pytorch/pytorch/pull/198529))

- Load compile packages (precompile, `aot_compile`, `caching_precompile`) on GPUs with the same architecture, not only the same name ([#204527](https://github.com/pytorch/pytorch/pull/204527))

- Support most `bytearray` methods and `complex` subclasses in compiled regions ([#199675](https://github.com/pytorch/pytorch/pull/199675), [#199810](https://github.com/pytorch/pytorch/pull/199810), [#199685](https://github.com/pytorch/pytorch/pull/199685), [#201363](https://github.com/pytorch/pytorch/pull/201363), [#200612](https://github.com/pytorch/pytorch/pull/200612), [#201965](https://github.com/pytorch/pytorch/pull/201965), [#201966](https://github.com/pytorch/pytorch/pull/201966), [#205462](https://github.com/pytorch/pytorch/pull/205462), [#204844](https://github.com/pytorch/pytorch/pull/204844), [#205200](https://github.com/pytorch/pytorch/pull/205200), [#205821](https://github.com/pytorch/pytorch/pull/205821), [#205781](https://github.com/pytorch/pytorch/pull/205781), [#200309](https://github.com/pytorch/pytorch/pull/200309), [#205394](https://github.com/pytorch/pytorch/pull/205394), [#205779](https://github.com/pytorch/pytorch/pull/205779), [#201964](https://github.com/pytorch/pytorch/pull/201964), [#205004](https://github.com/pytorch/pytorch/pull/205004), [#205003](https://github.com/pytorch/pytorch/pull/205003), [#201350](https://github.com/pytorch/pytorch/pull/201350), [#205726](https://github.com/pytorch/pytorch/pull/205726))

- Trace more builtins and object-model features, such as `mappingproxy`, `Class.mro()`, unbound builtin methods, `singledispatch`, `datetime` and function attributes ([#196902](https://github.com/pytorch/pytorch/pull/196902), [#196863](https://github.com/pytorch/pytorch/pull/196863), [#197056](https://github.com/pytorch/pytorch/pull/197056), [#206768](https://github.com/pytorch/pytorch/pull/206768), [#205738](https://github.com/pytorch/pytorch/pull/205738), [#205728](https://github.com/pytorch/pytorch/pull/205728), [#202839](https://github.com/pytorch/pytorch/pull/202839), [#203088](https://github.com/pytorch/pytorch/pull/203088), [#205517](https://github.com/pytorch/pytorch/pull/205517), [#204199](https://github.com/pytorch/pytorch/pull/204199), [#203086](https://github.com/pytorch/pytorch/pull/203086), [#205880](https://github.com/pytorch/pytorch/pull/205880), [#199880](https://github.com/pytorch/pytorch/pull/199880), [#202277](https://github.com/pytorch/pytorch/pull/202277), [#202279](https://github.com/pytorch/pytorch/pull/202279), [#202284](https://github.com/pytorch/pytorch/pull/202284), [#199787](https://github.com/pytorch/pytorch/pull/199787), [#202837](https://github.com/pytorch/pytorch/pull/202837), [#202838](https://github.com/pytorch/pytorch/pull/202838), [#199999](https://github.com/pytorch/pytorch/pull/199999))

- Support `hasattr`, hashing and `issubclass` on `autograd.Function` classes, and `ctx.set_output_grad_dtype` and `ctx.needs_input_grad` in compiled ones ([#196058](https://github.com/pytorch/pytorch/pull/196058), [#200311](https://github.com/pytorch/pytorch/pull/200311), [#202283](https://github.com/pytorch/pytorch/pull/202283))

- Avoid recompiles and graph breaks from integer arithmetic on inputs, dynamic slices, `mappingproxy` reads after dict mutation, and symbolic bools passed to ops such as `F.scaled_dot_product_attention` ([#198992](https://github.com/pytorch/pytorch/pull/198992), [#198988](https://github.com/pytorch/pytorch/pull/198988), [#203643](https://github.com/pytorch/pytorch/pull/203643), [#202378](https://github.com/pytorch/pytorch/pull/202378), [#206338](https://github.com/pytorch/pytorch/pull/206338), [#206124](https://github.com/pytorch/pytorch/pull/206124))

- Let `scan` bodies take aliased inputs that are not mutated, and honor activation checkpointing and SAC policies inside them ([#199688](https://github.com/pytorch/pytorch/pull/199688), [#203334](https://github.com/pytorch/pytorch/pull/203334), [#203534](https://github.com/pytorch/pytorch/pull/203534))
  <!-- REVIEW: #203334/#203534 change what scan bodies save, and some SAC tags/context_fns now raise; BC note? -->

- Explain more recompile reasons: tensor-subclass metadata, tuple-iterator length, and dict keys added after tracing ([#201776](https://github.com/pytorch/pytorch/pull/201776), [#201573](https://github.com/pytorch/pytorch/pull/201573), [#206307](https://github.com/pytorch/pytorch/pull/206307))

- Let out-of-tree accelerators customize attention fusion, TF32 matmul policy, capturable optimizers, CUDA Graph Trees and Triton `TensorDescriptor` factories ([#197882](https://github.com/pytorch/pytorch/pull/197882), [#196556](https://github.com/pytorch/pytorch/pull/196556), [#200484](https://github.com/pytorch/pytorch/pull/200484), [#194598](https://github.com/pytorch/pytorch/pull/194598), [#193971](https://github.com/pytorch/pytorch/pull/193971))

- Raise for an event recorded on a stream with a graph-input mutation only if the event escapes the compiled region ([#195573](https://github.com/pytorch/pytorch/pull/195573))

- Name `TORCH_TRACE` logs by `RANK` under torchelastic before `torch.distributed` initializes ([#202299](https://github.com/pytorch/pytorch/pull/202299))

## Inductor

- Define Triton kernels in Inductor's generated Python wrapper as module-level `@triton.jit` functions instead of source strings, and emit only the imports the wrapper uses, so output code is easier to read and edit ([#200502](https://github.com/pytorch/pytorch/pull/200502), [#200518](https://github.com/pytorch/pytorch/pull/200518), [#200491](https://github.com/pytorch/pytorch/pull/200491), [#200492](https://github.com/pytorch/pytorch/pull/200492), [#200493](https://github.com/pytorch/pytorch/pull/200493), [#200494](https://github.com/pytorch/pytorch/pull/200494), [#200495](https://github.com/pytorch/pytorch/pull/200495), [#200496](https://github.com/pytorch/pytorch/pull/200496), [#200497](https://github.com/pytorch/pytorch/pull/200497), [#200499](https://github.com/pytorch/pytorch/pull/200499), [#200500](https://github.com/pytorch/pytorch/pull/200500), [#200501](https://github.com/pytorch/pytorch/pull/200501), [#200519](https://github.com/pytorch/pytorch/pull/200519), [#200520](https://github.com/pytorch/pytorch/pull/200520), [#200522](https://github.com/pytorch/pytorch/pull/200522))
  <!-- REVIEW: Tools that scrape `async_compile.triton(` from output code no longer find kernels; BC note? (not run: needs GPU) -->

- Support dynamic shapes in the NVGEMM backend for `mm`, `addmm`, `bmm`, NVFP4/MXFP8 scaled mm and grouped GEMM ([#206536](https://github.com/pytorch/pytorch/pull/206536), [#200458](https://github.com/pytorch/pytorch/pull/200458))

- Let `torch.compiler.precompile` artifacts serve without compiling by freezing their Triton and C++ kernels ([#198788](https://github.com/pytorch/pytorch/pull/198788), [#198952](https://github.com/pytorch/pytorch/pull/198952), [#198954](https://github.com/pytorch/pytorch/pull/198954), [#198955](https://github.com/pytorch/pytorch/pull/198955), [#202254](https://github.com/pytorch/pytorch/pull/202254))

- Add Inductor configs `max_autotune_gemm_min_sms` (GEMM templates on GPUs with few SMs), `max_autotune_reduction`, `avoid_modular_indexing`, `avoid_32bit_indexing_guards`, `reinplace_whenever_possible`, `reorder_for_peak_memory_preserve_collective_order`, and `cpp.extra_cflags`/`cpp.extra_ldflags` ([#201583](https://github.com/pytorch/pytorch/pull/201583), [#205532](https://github.com/pytorch/pytorch/pull/205532), [#203527](https://github.com/pytorch/pytorch/pull/203527), [#200811](https://github.com/pytorch/pytorch/pull/200811), [#205356](https://github.com/pytorch/pytorch/pull/205356), [#205256](https://github.com/pytorch/pytorch/pull/205256), [#205594](https://github.com/pytorch/pytorch/pull/205594))

- Make deterministic and `batch_invariant` results independent of autotuned block sizes, and add `triton.enable_fp_fusion` ([#204322](https://github.com/pytorch/pytorch/pull/204322), [#202218](https://github.com/pytorch/pytorch/pull/202218))

- Match eager bitwise for `sigmoid`, `relu` and float-to-small-integer casts under `numerics="strict"` on NVIDIA GPUs ([#199778](https://github.com/pytorch/pytorch/pull/199778), [#199788](https://github.com/pytorch/pytorch/pull/199788), [#199840](https://github.com/pytorch/pytorch/pull/199840))

- Allow `combo_kernels`, `max_autotune_pointwise` and `max_autotune_gemm` in `torch.compiler.nested_compile_region` config patches ([#203530](https://github.com/pytorch/pytorch/pull/203530), [#205099](https://github.com/pytorch/pytorch/pull/205099))

- Cache FX graphs that contain ordered effectful custom ops (`with_effects`) ([#200187](https://github.com/pytorch/pytorch/pull/200187))

- Add lowerings for `adaptive_avg_pool2d` backward and, on every backend including CPU, for jagged/padded-dense conversions ([#201075](https://github.com/pytorch/pytorch/pull/201075), [#197806](https://github.com/pytorch/pytorch/pull/197806))

- Enable the B2B GEMM pass, `pad_mm` and the flex decoding split-KV heuristic on non-CUDA devices ([#204568](https://github.com/pytorch/pytorch/pull/204568), [#196260](https://github.com/pytorch/pytorch/pull/196260), [#196736](https://github.com/pytorch/pytorch/pull/196736))

- Support flex GEMM on SM110 and add the Radeon PRO W7900 and GB300 Max-Q to Inductor's device table ([#200432](https://github.com/pytorch/pytorch/pull/200432), [#198483](https://github.com/pytorch/pytorch/pull/198483), [#199952](https://github.com/pytorch/pytorch/pull/199952))

- Add FlyDSL MXFP8 grouped GEMM choices for `F.scaled_grouped_mm` on ROCm gfx950, and keep the Triton `mm` template when decompose-K is on ([#198845](https://github.com/pytorch/pytorch/pull/198845), [#196883](https://github.com/pytorch/pytorch/pull/196883), [#198621](https://github.com/pytorch/pytorch/pull/198621))

- Add Triton as a decompose-K partial-BMM backend (`triton.decompose_k_bmm_backends`) ([#195776](https://github.com/pytorch/pytorch/pull/195776))

- Include the default persistent-reduction config in the max-autotune search ([#194887](https://github.com/pytorch/pytorch/pull/194887))

- Apply Conv-BN eval fusion to convolutions with string `padding` ([#206601](https://github.com/pytorch/pytorch/pull/206601))

- Support `triton.enable_pdl` in the static Triton launcher ([#202126](https://github.com/pytorch/pytorch/pull/202126))

- Add module and weight names to provenance `kernel_information.json`, and the kernel name to `nan_asserts` failures ([#204539](https://github.com/pytorch/pytorch/pull/204539), [#204043](https://github.com/pytorch/pytorch/pull/204043))

- Make `backend="cudagraphs"` skip graphs with CPU nodes instead of failing; `override_cudagraphs(fwd=True)` now only warns under `cpp_wrapper`, `fx_wrapper` or AOT ([#203410](https://github.com/pytorch/pytorch/pull/203410))
  <!-- REVIEW: Is the override_cudagraphs(fwd=True) change under cpp_wrapper/fx_wrapper/AOT a fix or a bc breaking change? -->

- Support pointwise and reduction tiling over more than three dimensions with `torch._inductor.config.triton.max_tiles > 3` (default unchanged) ([#204324](https://github.com/pytorch/pytorch/pull/204324))

- Add `torch._inductor.config.trace.provenance_profiler_markers` (`TORCHINDUCTOR_PROVENANCE_PROFILER_MARKERS=1`) to emit a profiler event tying each kernel launch to its provenance debug handle ([#200378](https://github.com/pytorch/pytorch/pull/200378))

## Ahead-Of-Time Inductor (AOTI)

- Support `torch.bmm` with `out_dtype` and ops that return tensor lists in AOTInductor and `cpp_wrapper` ([#202979](https://github.com/pytorch/pytorch/pull/202979), [#202687](https://github.com/pytorch/pytorch/pull/202687))
- Support `aot_inductor.weight_use_caching_allocator` on XPU ([#201813](https://github.com/pytorch/pytorch/pull/201813))
- Report the actual accelerator, not CUDA, in generated AOT repros ([#196210](https://github.com/pytorch/pytorch/pull/196210))
- Record runtime-only GEMMs and dynamic-shape entries in TunableOp results for AOTInductor models ([#199089](https://github.com/pytorch/pytorch/pull/199089))

## Composability

- Add a core ATen decomposition for `aten._trilinear` (used by `nn.Bilinear`) so Inductor lowers it to batched matmuls ([#202958](https://github.com/pytorch/pytorch/pull/202958))
- Add meta implementations for `torch.histogram`, so it works with fake tensors, export and symbolic tracing ([#202037](https://github.com/pytorch/pytorch/pull/202037))
- Propagate `c10::BackendMeta` from real tensors to fake tensors, so PrivateUse1 backends keep their backend metadata under `torch.compile` ([#186324](https://github.com/pytorch/pytorch/pull/186324))

## C++ Frontend

- Use the in-process fast symbolizer by default for C++ stack traces, restoring file and line info ([#195800](https://github.com/pytorch/pytorch/pull/195800))
- Support MTIA in stable ABI `DeviceType` conversions ([#205835](https://github.com/pytorch/pytorch/pull/205835))
- Add `C10_LIFETIMEBOUND` and `[[nodiscard]]` to `c10` containers and `weak_intrusive_ptr` to flag dangling references and dropped results ([#201645](https://github.com/pytorch/pytorch/pull/201645), [#201646](https://github.com/pytorch/pytorch/pull/201646), [#201647](https://github.com/pytorch/pytorch/pull/201647), [#201648](https://github.com/pytorch/pytorch/pull/201648), [#190368](https://github.com/pytorch/pytorch/pull/190368))

## Release Engineering

- Add CUDA 13.5 (`cu135`) wheels and libtorch for Linux x86_64, Linux aarch64 and Windows, and CUDA 13.5 Docker images ([#204391](https://github.com/pytorch/pytorch/pull/204391), [#204828](https://github.com/pytorch/pytorch/pull/204828), [#205032](https://github.com/pytorch/pytorch/pull/205032), [#204535](https://github.com/pytorch/pytorch/pull/204535), [#203610](https://github.com/pytorch/pytorch/pull/203610), [#203611](https://github.com/pytorch/pytorch/pull/203611), [#203612](https://github.com/pytorch/pytorch/pull/203612), [#205742](https://github.com/pytorch/pytorch/pull/205742), [#204724](https://github.com/pytorch/pytorch/pull/204724))

- Upgrade cuDNN to 9.28.1 and NCCL to 2.32.3 in the CUDA wheels ([#204817](https://github.com/pytorch/pytorch/pull/204817), [#199979](https://github.com/pytorch/pytorch/pull/199979))

- Upgrade the XPU wheels to Intel Deep Learning Essentials 2026.2, OMIX 0.5.0 and `intel-pti` 1.2.1, and ship one `cp312-abi3` XPU Triton wheel for Python 3.12+ ([#202396](https://github.com/pytorch/pytorch/pull/202396), [#206796](https://github.com/pytorch/pytorch/pull/206796), [#205857](https://github.com/pytorch/pytorch/pull/205857))

- Build the Python 3.15 and 3.15t wheels against the final CPython 3.15 release ([#203429](https://github.com/pytorch/pytorch/pull/203429))

- Raise the minimum `typing-extensions` to 4.15.0 ([#186969](https://github.com/pytorch/pytorch/pull/186969))

- Shrink the CUDA wheels by compressing their ahead-of-time compiled CuTeDSL and Triton kernels ([#205671](https://github.com/pytorch/pytorch/pull/205671))
  <!-- REVIEW: add the wheel size reduction if known. -->

- Put the pinned dependencies in their own layer of the official Docker images, so pulling a newer image downloads less ([#203226](https://github.com/pytorch/pytorch/pull/203226))
  <!-- REVIEW: confirm layer reuse works, incl. release images. -->

## CUDA

- Add a cuBLASLt backend for `scaled_grouped_mm` with FP8 tensorwise, groupwise and Hopper block scaling ([#199525](https://github.com/pytorch/pytorch/pull/199525), [#199527](https://github.com/pytorch/pytorch/pull/199527))
- Reuse memory between CUDA graph captures and their conditional node bodies ([#192098](https://github.com/pytorch/pytorch/pull/192098))
- Make CUDA `median(dim)` and `nanmedian(dim)` deterministic, returning the first tied index ([#199947](https://github.com/pytorch/pytorch/pull/199947))
- Release the GIL during `UntypedStorage.copy_`; retry cuBLAS handle creation on allocation failure ([#200489](https://github.com/pytorch/pytorch/pull/200489), [#201732](https://github.com/pytorch/pytorch/pull/201732))
- Support `MemPool` with `cudaMallocAsync`, and report requested pinned allocation sizes in memory snapshots ([#192464](https://github.com/pytorch/pytorch/pull/192464), [#200426](https://github.com/pytorch/pytorch/pull/200426))
- Add `pci_bus_id`, `pci_device_id`, `pci_domain_id` to device-properties stubs ([#205597](https://github.com/pytorch/pytorch/pull/205597))
- Upgrade NVSHMEM to 3.8.0 ([#198406](https://github.com/pytorch/pytorch/pull/198406))
- Annotate the batched memcpy nodes that CUDA 13.5 can capture in CUDA graphs, so `torch.cuda.graph` kernel annotations cover them ([#205997](https://github.com/pytorch/pytorch/pull/205997))

## cuDNN

- Size the cuDNN convolution benchmark workspace only from configurations within the benchmark limit ([#203648](https://github.com/pytorch/pytorch/pull/203648))

## CPU (x86)

- Compute vectorized CPU kernel tails with masked vector ops, which can change their last bits ([#200101](https://github.com/pytorch/pytorch/pull/200101))
- Upgrade oneDNN to 3.14.1 ([#202414](https://github.com/pytorch/pytorch/pull/202414))

## CPU (AArch64)

- Match x86 AVX2 numerics in NEON `layer_norm` and `group_norm` statistics ([#204869](https://github.com/pytorch/pytorch/pull/204869))

## MPS

- Add MPS `legendre_polynomial_p`, `airy_ai` and `segment_reduce` ([#195226](https://github.com/pytorch/pytorch/pull/195226), [#195264](https://github.com/pytorch/pytorch/pull/195264), [#197014](https://github.com/pytorch/pytorch/pull/197014))
- Support fp8 dtypes, Helion kernels and large fused kernels in `torch.compile` on MPS ([#206056](https://github.com/pytorch/pytorch/pull/206056), [#204352](https://github.com/pytorch/pytorch/pull/204352), [#202180](https://github.com/pytorch/pytorch/pull/202180))
- Support uneven adaptive average pooling, 64-bit `linalg.cross` indexing and more deterministic backward ops on MPS ([#201751](https://github.com/pytorch/pytorch/pull/201751), [#203938](https://github.com/pytorch/pytorch/pull/203938), [#197506](https://github.com/pytorch/pytorch/pull/197506))
- Run `nn.LSTM` in lower precision under `torch.autocast("mps")` ([#204653](https://github.com/pytorch/pytorch/pull/204653))
- Add `torch.mps.Stream.query()`, `Stream(device=...)`, `Event` stream arguments and `torch.backends.mps.is_mpp_available()` ([#204528](https://github.com/pytorch/pytorch/pull/204528), [#203622](https://github.com/pytorch/pytorch/pull/203622), [#194111](https://github.com/pytorch/pytorch/pull/194111), [#206525](https://github.com/pytorch/pytorch/pull/206525))
- Add `mps_large_alloc_threshold_mb` to `PYTORCH_ALLOC_CONF` ([#188804](https://github.com/pytorch/pytorch/pull/188804))
- Shrink macOS `libtorch_cpu.dylib` by about 111 MiB ([#197529](https://github.com/pytorch/pytorch/pull/197529))
- Name the overflowing value in MPS range errors ([#201934](https://github.com/pytorch/pytorch/pull/201934))

## ROCm

- Upgrade AOTriton to 0.15b, adding gfx1250 and initial gfx1170/gfx1171 support and fixing SDPA issues on gfx950, gfx1100 and gfx1201 ([#204115](https://github.com/pytorch/pytorch/pull/204115))

- Extend gfx1250 support to hipBLASLt on newer runtimes, rocSHMEM and CK SDPA ([#199879](https://github.com/pytorch/pytorch/pull/199879), [#202501](https://github.com/pytorch/pytorch/pull/202501), [#205552](https://github.com/pytorch/pytorch/pull/205552))

- Add gfx1170/gfx1171 support for hipBLASLt, FP8 `scaled_mm` and `_weight_int4pack_mm` ([#200757](https://github.com/pytorch/pytorch/pull/200757), [#205176](https://github.com/pytorch/pytorch/pull/205176))

- Support rowwise FP8 `torch._scaled_mm` on Windows ([#201712](https://github.com/pytorch/pytorch/pull/201712))

- Honor stream priorities in captured CUDA graphs on ROCm 10.2+ ([#205744](https://github.com/pytorch/pytorch/pull/205744))

- Support `CUDAExtension(dlink=True)` and `dlink_libraries` ([#203468](https://github.com/pytorch/pytorch/pull/203468))

- Add device-side `alltoall` and `broadcast` to the rocSHMEM Triton backend ([#202454](https://github.com/pytorch/pytorch/pull/202454))

- Expose `shared_memory_per_block_optin` in `torch.cuda.get_device_properties()` ([#198198](https://github.com/pytorch/pytorch/pull/198198))

- Add channels-last `conv3d` to Inductor's CK convolution backend and skip grouped convolutions there ([#201285](https://github.com/pytorch/pytorch/pull/201285))

- Add opt-in round-to-nearest TF32 rounding on MI300 with `TORCH_GFX942_ENABLE_RN=1` ([#200788](https://github.com/pytorch/pytorch/pull/200788))
  <!-- REVIEW: the PR calls this path private; confirm the env var should be advertised. -->

- Add `torch.cuda.get_device_properties().xcc_count`, the number of XCCs (accelerator complex dies) on AMD Instinct GPUs; it is `None` on CUDA builds and before ROCm 7.0 ([#204837](https://github.com/pytorch/pytorch/pull/204837))

- Add fp32 support to the ROCm CK-Tile grouped GEMM backend on gfx942 and gfx950 ([#202073](https://github.com/pytorch/pytorch/pull/202073))

- Re-enable Inductor's Origami GEMM heuristics on ROCm 10.0 and newer when `rocm-origami` 0.0.3 or newer is installed; older versions log a warning and disable Origami ([#201122](https://github.com/pytorch/pytorch/pull/201122))

## XPU

- Support IPC for `torch.Event(interprocess=True)` and expandable-segment memory ([#193165](https://github.com/pytorch/pytorch/pull/193165), [#201169](https://github.com/pytorch/pytorch/pull/201169), [#201041](https://github.com/pytorch/pytorch/pull/201041))

- Support fp32 scales with bf16/fp16 inputs in int4 weight-only matmul and `float8_e8m0fnu` blockwise scales in `torch._scaled_mm` ([#194692](https://github.com/pytorch/pytorch/pull/194692), [#195565](https://github.com/pytorch/pytorch/pull/195565))

- Support `zero_()` for bit and float4 dtypes, `sspaddmm.out`, `torch.hash_tensor(out=)` and unsigned `_foreach_copy_` ([#202337](https://github.com/pytorch/pytorch/pull/202337), [#200708](https://github.com/pytorch/pytorch/pull/200708), [#204393](https://github.com/pytorch/pytorch/pull/204393), [#204228](https://github.com/pytorch/pytorch/pull/204228))

- Use the PyTorch device index as the DLPack `device_id`, as CUDA does ([#203552](https://github.com/pytorch/pytorch/pull/203552))
  <!-- REVIEW: device_id changes on multi-platform hosts; bc breaking? -->

- Record peer-to-peer copies in profiler traces ([#198861](https://github.com/pytorch/pytorch/pull/198861))

- Raise usable memory on Linux discrete GPUs to 98% with newer drivers ([#202689](https://github.com/pytorch/pytorch/pull/202689))

- Shorten `torch.xpu.utilization`, `power_draw` and `memory_usage` sampling to 100 ms ([#198401](https://github.com/pytorch/pytorch/pull/198401))

- Upgrade oneDNN to v3.14, and add Nova Lake S and Crescent Island to the default AOT targets ([#202196](https://github.com/pytorch/pytorch/pull/202196), [#205300](https://github.com/pytorch/pytorch/pull/205300), [#206469](https://github.com/pytorch/pytorch/pull/206469))

- Enable `_flash_attention_forward` and `_flash_attention_backward` on XPU, so the SDPA flash attention backend works on Intel GPUs ([#181559](https://github.com/pytorch/pytorch/pull/181559))

- Support `torch.histogramdd` on XPU ([#205645](https://github.com/pytorch/pytorch/pull/205645))

## Complex Frontend

- Extend experimental complex support in `torch.compile` to in-place views, FFT, linalg and more ops, and fix `view_as_complex`, `complex` and `polar` on real inputs ([#203014](https://github.com/pytorch/pytorch/pull/203014), [#203007](https://github.com/pytorch/pytorch/pull/203007), [#201703](https://github.com/pytorch/pytorch/pull/201703), [#204779](https://github.com/pytorch/pytorch/pull/204779))

## JIT

- Support float8, float4 and unsigned dtypes in the C++ unpickler, and pickling in the lite interpreter ([#199208](https://github.com/pytorch/pytorch/pull/199208), [#203382](https://github.com/pytorch/pytorch/pull/203382))
- Add C++ flag `torch_jit_release_simple_executor_graph` to free compiled executor graphs ([#200948](https://github.com/pytorch/pytorch/pull/200948))
- Show element types in custom-op schema errors for lists and tuples ([#199351](https://github.com/pytorch/pytorch/pull/199351))

## Sparse Frontend

- Support `keepdim=True` and `dtype` in `torch.norm` on sparse COO tensors ([#192443](https://github.com/pytorch/pytorch/pull/192443))
- Key tuned Triton BSR kernel parameters by the input's device, for non-CUDA accelerators ([#194176](https://github.com/pytorch/pytorch/pull/194176))

# Bug Fixes

## Python Frontend

- Fix biased `torch.multinomial` samples for float16 and bfloat16, and support more than 2**24 categories ([#204161](https://github.com/pytorch/pytorch/pull/204161), [#204153](https://github.com/pytorch/pytorch/pull/204153))
- Fix wrong results from CPU `torch.gather` with expanded int32 indices and from CUDA `torch.split_with_sizes_copy(..., out=...)` with transposed inputs ([#204546](https://github.com/pytorch/pytorch/pull/204546), [#203892](https://github.com/pytorch/pytorch/pull/203892))
- Fix `Future.set_exception` storing the exception as a value; `torch.futures.collect_all`, `wait` and RPC now see the failure ([#204279](https://github.com/pytorch/pytorch/pull/204279))
- Improve the accuracy of `torch.special` Bessel and Airy functions and of `torch.erfinv` ([#201324](https://github.com/pytorch/pytorch/pull/201324), [#201187](https://github.com/pytorch/pytorch/pull/201187))
- Fix `torch.from_file(..., shared=True)` overwriting a file's first byte, and `torch.save` crashing on Windows ARM64 when `write()` raises ([#204910](https://github.com/pytorch/pytorch/pull/204910), [#197475](https://github.com/pytorch/pytorch/pull/197475))
- Fix `Tensor.const_data_ptr()` on redispatching tensor subclasses, and the `Tensor.size` and `permute` signatures in `torch.overrides.get_testing_overrides()` ([#199781](https://github.com/pytorch/pytorch/pull/199781), [#204277](https://github.com/pytorch/pytorch/pull/204277))
- Fix `torch.utils.collect_env` crashes with xpu-smi 2.x and on localized Windows ([#202717](https://github.com/pytorch/pytorch/pull/202717), [#204785](https://github.com/pytorch/pytorch/pull/204785))
- Drop the misleading "on CPU" from `torch.sort` and `torch.topk` dtype errors ([#199470](https://github.com/pytorch/pytorch/pull/199470))
- Fix `torch.segment_reduce` losing precision for float16 and bfloat16 inputs on CPU and CUDA by accumulating in float ([#204079](https://github.com/pytorch/pytorch/pull/204079))

## torch.nn

- Fix CPU `F.interpolate` with output width 1, ROCm nearest 2-D backward and `grid_sample` on huge inputs ([#204534](https://github.com/pytorch/pytorch/pull/204534), [#198196](https://github.com/pytorch/pytorch/pull/198196), [#204493](https://github.com/pytorch/pytorch/pull/204493))
- Fix mixed-dtype `huber_loss` backward, zero `binary_cross_entropy_with_logits` gradients for large logits, cuDNN `CTCLoss` with strided `log_probs`, and oversized reduced `mse_loss`/`smooth_l1_loss` outputs ([#192027](https://github.com/pytorch/pytorch/pull/192027), [#202129](https://github.com/pytorch/pytorch/pull/202129), [#203097](https://github.com/pytorch/pytorch/pull/203097), [#199823](https://github.com/pytorch/pytorch/pull/199823), [#200894](https://github.com/pytorch/pytorch/pull/200894))
- Fix CUDA `layer_norm`/`rms_norm` half-precision weight gradients past 65,536 rows and nonzero `LayerNorm` output on constant rows ([#201867](https://github.com/pytorch/pytorch/pull/201867), [#205793](https://github.com/pytorch/pytorch/pull/205793))
- Fix SDPA misaligned-address errors, a mem-efficient backward segfault with CUDA graphs, cuDNN `varlen_attn` `q` gradients for fused QKV views, and pickling of `SDPBackend` ([#199304](https://github.com/pytorch/pytorch/pull/199304), [#201128](https://github.com/pytorch/pytorch/pull/201128), [#205562](https://github.com/pytorch/pytorch/pull/205562), [#200977](https://github.com/pytorch/pytorch/pull/200977))
- Fix memory errors in `rrelu_with_noise` and CUDA `adaptive_avg_pool3d`; allow zero-channel `adaptive_avg_pool3d` input ([#196087](https://github.com/pytorch/pytorch/pull/196087), [#196088](https://github.com/pytorch/pytorch/pull/196088), [#202738](https://github.com/pytorch/pytorch/pull/202738))

## Optimizer

- Fix `swa_utils.update_bn` resetting every submodule to the root module's training mode ([#205939](https://github.com/pytorch/pytorch/pull/205939))

## Distributed

- Fix pipeline hangs on ROCm with a shared P2P group, and `Can't detach views in-place` in split-backward schedules ([#204061](https://github.com/pytorch/pytorch/pull/204061), [#200199](https://github.com/pytorch/pytorch/pull/200199))
- Fix RNG op compile failures and skipped joint-graph pattern passes under `compile_on_one_rank` ([#196152](https://github.com/pytorch/pytorch/pull/196152), [#201491](https://github.com/pytorch/pytorch/pull/201491))
- Fix eager `DeviceMesh` subgroup rank order, and eager `init_device_mesh` on backends without split support such as XCCL ([#201949](https://github.com/pytorch/pytorch/pull/201949), [#187891](https://github.com/pytorch/pytorch/pull/187891))
- Fix intermittent `Cannot call numel() on tensor with symbolic sizes/strides` compiling DDP ([#199422](https://github.com/pytorch/pytorch/pull/199422))
- Fix Mooncake transfers in `torch.distributed._transport` sometimes never completing ([#203623](https://github.com/pytorch/pytorch/pull/203623))

## Distributed (c10d)

- Fix hangs and races in the `nccl` backend around timeouts, `shutdown()`, `shrink_group`, `barrier()`, `reconfigure()` and CUDA graphs ([#197467](https://github.com/pytorch/pytorch/pull/197467), [#199429](https://github.com/pytorch/pytorch/pull/199429), [#199237](https://github.com/pytorch/pytorch/pull/199237), [#200673](https://github.com/pytorch/pytorch/pull/200673), [#194775](https://github.com/pytorch/pytorch/pull/194775), [#202783](https://github.com/pytorch/pytorch/pull/202783), [#205578](https://github.com/pytorch/pytorch/pull/205578), [#198873](https://github.com/pytorch/pytorch/pull/198873), [#199439](https://github.com/pytorch/pytorch/pull/199439), [#206476](https://github.com/pytorch/pytorch/pull/206476))

- Fix `split_group` crashes and errors with `device_id` groups and Python `Backend` subclasses ([#200680](https://github.com/pytorch/pytorch/pull/200680), [#202072](https://github.com/pytorch/pytorch/pull/202072), [#202194](https://github.com/pytorch/pytorch/pull/202194), [#200252](https://github.com/pytorch/pytorch/pull/200252), [#199924](https://github.com/pytorch/pytorch/pull/199924), [#200207](https://github.com/pytorch/pytorch/pull/200207))

- Fix memory leaks, deadlocks and wrong results in symmetric memory, including on ROCm ([#200021](https://github.com/pytorch/pytorch/pull/200021), [#200738](https://github.com/pytorch/pytorch/pull/200738), [#201842](https://github.com/pytorch/pytorch/pull/201842), [#201284](https://github.com/pytorch/pytorch/pull/201284), [#199618](https://github.com/pytorch/pytorch/pull/199618), [#201259](https://github.com/pytorch/pytorch/pull/201259), [#199418](https://github.com/pytorch/pytorch/pull/199418), [#201446](https://github.com/pytorch/pytorch/pull/201446), [#205273](https://github.com/pytorch/pytorch/pull/205273), [#202590](https://github.com/pytorch/pytorch/pull/202590), [#205968](https://github.com/pytorch/pytorch/pull/205968))

- Raise clear symmetric memory errors during CUDA graph capture, for a long `TMPDIR`, or with NCCL older than 2.28 ([#197857](https://github.com/pytorch/pytorch/pull/197857), [#204252](https://github.com/pytorch/pytorch/pull/204252), [#185227](https://github.com/pytorch/pytorch/pull/185227))

- Fix a `TCPStore` warning, `PrefixStore` barrier timeouts, and garbled log addresses ([#205863](https://github.com/pytorch/pytorch/pull/205863), [#201558](https://github.com/pytorch/pytorch/pull/201558), [#205933](https://github.com/pytorch/pytorch/pull/205933))

- Fix `gather_single`, FP8 `broadcast` and `comm_name` in the `nccl` backend ([#205316](https://github.com/pytorch/pytorch/pull/205316), [#189348](https://github.com/pytorch/pytorch/pull/189348), [#199590](https://github.com/pytorch/pytorch/pull/199590))

- Fix a Gloo deadlock under `torch.compile` ([#206050](https://github.com/pytorch/pytorch/pull/206050))

- Fix `FakeProcessGroup` collectives breaking backward ([#201606](https://github.com/pytorch/pytorch/pull/201606))

- Fix NIXL transport hangs; remove the `enable_prog_thread` argument ([#202387](https://github.com/pytorch/pytorch/pull/202387), [#205197](https://github.com/pytorch/pytorch/pull/205197))
  <!-- REVIEW: owner may want #205197 under bc breaking -->

- Retire Flight Recorder entries for coalesced P2P ops at batch completion ([#203539](https://github.com/pytorch/pytorch/pull/203539))

- Fix token-switch MoE dispatch crashes and offsets, and the `nccl4py` entry point ([#197194](https://github.com/pytorch/pytorch/pull/197194), [#200863](https://github.com/pytorch/pytorch/pull/200863))

## Distributed Checkpointing

- Fix staging DTensors whose local tensor is an offset view ([#204440](https://github.com/pytorch/pytorch/pull/204440))
- Fix `QuantizedHuggingFaceStorageReader` loading only part of each MXFP4 tensor ([#200408](https://github.com/pytorch/pytorch/pull/200408))
- Fix `set_optimizer_state_dict` with `flatten_optimizer_state_dict=True` not reporting missing state under `strict=True` ([#192239](https://github.com/pytorch/pytorch/pull/192239))
- Fix `get_state_dict` raising for parameters whose `grad_dtype` differs from their dtype ([#191925](https://github.com/pytorch/pytorch/pull/191925))
- Fix `HuggingFaceStorageWriter` with non-contiguous tensors, and invalid headers from safetensors consolidation ([#200958](https://github.com/pytorch/pytorch/pull/200958), [#202990](https://github.com/pytorch/pytorch/pull/202990))
- Fix `FileSystemWriter` reporting success when a writer thread failed ([#191899](https://github.com/pytorch/pytorch/pull/191899))

## DTensor

- Fix `copy.deepcopy`, `torch.save` and pickling of DTensors whose local tensor is an offset view (`invalid python storage` errors) ([#203963](https://github.com/pytorch/pytorch/pull/203963))
- Fix DTensor random ops: identical values on every shard for `exponential_`, `log_normal_`, `geometric_` and `multinomial`, and wrong gradients when compiled under activation checkpointing ([#199643](https://github.com/pytorch/pytorch/pull/199643), [#201456](https://github.com/pytorch/pytorch/pull/201456))
- Fix missing sharding strategies for pooling backward and for ops whose decomposition asserts ([#182526](https://github.com/pytorch/pytorch/pull/182526), [#200515](https://github.com/pytorch/pytorch/pull/200515))
- Fix wrong results from fp16/bf16 norm overflow (zeroing `clip_grad_norm_` gradients), `Partial` inputs holding NaN or inf, empty-`dim` reductions, and `_scaled_mm` with 2D scales ([#203915](https://github.com/pytorch/pytorch/pull/203915), [#205431](https://github.com/pytorch/pytorch/pull/205431), [#206389](https://github.com/pytorch/pytorch/pull/206389), [#200368](https://github.com/pytorch/pytorch/pull/200368))
- Fix `AttributeError` loading a cached compiled DTensor program built with `compile_on_one_rank` ([#206146](https://github.com/pytorch/pytorch/pull/206146))

## Distributed FSDP2

- Fix integer `reshard_after_forward` failing with groups unused in backward or `Shard(i > 0)` parameters ([#199729](https://github.com/pytorch/pytorch/pull/199729), [#200985](https://github.com/pytorch/pytorch/pull/200985))
- Fix size-1 shard groups dropping all-gather extension payloads and dividing gradients twice ([#200986](https://github.com/pytorch/pytorch/pull/200986), [#203693](https://github.com/pytorch/pytorch/pull/203693))

## Distributed Sharded

- Fix `ShardedGradScaler` not backing off the scale with CPU-offloaded gradients ([#203513](https://github.com/pytorch/pytorch/pull/203513))

## TorchElastic

- Fix the elastic agent ignoring `shutdown_timeout` when stopping workers ([#192815](https://github.com/pytorch/pytorch/pull/192815))

## Linear Algebra Frontend

- Fix wrong forward-mode AD for `householder_product`, `triangular_solve` and `cholesky_solve`, and limit `cholesky_solve` derivatives to the triangle it reads ([#199656](https://github.com/pytorch/pytorch/pull/199656), [#198602](https://github.com/pytorch/pytorch/pull/198602), [#202468](https://github.com/pytorch/pytorch/pull/202468))
- Fix `torch.linalg.lstsq` on empty inputs, including `gelsd`/`gelss` segfaults, and on CUDA when `A`'s batch broadcasts ([#199696](https://github.com/pytorch/pytorch/pull/199696), [#203043](https://github.com/pytorch/pytorch/pull/203043))
- Fix wrong CUDA results from batched `solve_triangular` with very wide `B`, and `eig` overwriting column-major inputs ([#187717](https://github.com/pytorch/pytorch/pull/187717), [#206233](https://github.com/pytorch/pytorch/pull/206233))
- Fix batched `inv`, `solve`, `qr`, `cholesky` and related ops failing with over 65535 matrices ([#192612](https://github.com/pytorch/pytorch/pull/192612))
- Fix inaccurate small singular values from `svd` and memory errors in batched `eigh` on ROCm ([#199396](https://github.com/pytorch/pytorch/pull/199396), [#199196](https://github.com/pytorch/pytorch/pull/199196))
- Fix `torch.geqrf(..., out=...)` restriding empty `out` tensors of the right shape ([#206909](https://github.com/pytorch/pytorch/pull/206909))
- Fix TunableOp reusing GEMM solutions tuned for another epilogue or bias layout, and holding its results file open ([#204036](https://github.com/pytorch/pytorch/pull/204036), [#202380](https://github.com/pytorch/pytorch/pull/202380), [#203516](https://github.com/pytorch/pytorch/pull/203516))

## Profiler

- Fix crashes at exit with a running profiler and in the ROCm profiler ([#195837](https://github.com/pytorch/pytorch/pull/195837), [#201655](https://github.com/pytorch/pytorch/pull/201655), [#201177](https://github.com/pytorch/pytorch/pull/201177), [#199973](https://github.com/pytorch/pytorch/pull/199973))
- Fix wrong event timestamps at teardown and clock calibration ([#206299](https://github.com/pytorch/pytorch/pull/206299), [#206495](https://github.com/pytorch/pytorch/pull/206495), [#202270](https://github.com/pytorch/pytorch/pull/202270))
- Fix `record_shapes=True` misattributing shapes with placeholder tensors ([#200964](https://github.com/pytorch/pytorch/pull/200964))
- Fix CUDA event-record correlation with CUDA 13 and hangs on older drivers ([#202133](https://github.com/pytorch/pytorch/pull/202133))
- Fix compressed, Python and Cuspy trace exports, and a spurious activity-type warning ([#202449](https://github.com/pytorch/pytorch/pull/202449), [#202219](https://github.com/pytorch/pytorch/pull/202219), [#204196](https://github.com/pytorch/pytorch/pull/204196), [#205783](https://github.com/pytorch/pytorch/pull/205783), [#206570](https://github.com/pytorch/pytorch/pull/206570), [#202249](https://github.com/pytorch/pytorch/pull/202249))
- Fix expandable segments in the memory visualizer timeline ([#199348](https://github.com/pytorch/pytorch/pull/199348))

## FX

- Fix `GraphModule` codegen for keyword arguments named like Python keywords, and unpickling graphs with `cond`, `while_loop`, `scan` or `flex_attention` ([#199930](https://github.com/pytorch/pytorch/pull/199930), [#200792](https://github.com/pytorch/pytorch/pull/200792))
- Fix `torch.fx.wrap` tracing with patches already applied, lazy imports, or imports on other threads ([#201464](https://github.com/pytorch/pytorch/pull/201464), [#202252](https://github.com/pytorch/pytorch/pull/202252), [#205435](https://github.com/pytorch/pytorch/pull/205435))
- Fix `make_fx` misplacing `torch.autocast` blocks in nested pre-dispatch traces, and recursing forever with DTensor ([#205995](https://github.com/pytorch/pytorch/pull/205995), [#202428](https://github.com/pytorch/pytorch/pull/202428))
- Fix `KeyError` and wrong names when re-registering pytree types without `serialized_type_name` ([#202974](https://github.com/pytorch/pytorch/pull/202974))
- Fix wrong dynamic-shape results for `round()` of a `SymInt` with negative `ndigits`, `x < x`, float guards, and stale cached answers ([#199897](https://github.com/pytorch/pytorch/pull/199897), [#201524](https://github.com/pytorch/pytorch/pull/201524), [#202324](https://github.com/pytorch/pytorch/pull/202324), [#202505](https://github.com/pytorch/pytorch/pull/202505), [#203252](https://github.com/pytorch/pytorch/pull/203252), [#203253](https://github.com/pytorch/pytorch/pull/203253), [#205425](https://github.com/pytorch/pytorch/pull/205425))
- Fix Inductor's FX wrapper backend with symbolic extern kernel arguments, dtype views and Triton constexpr arguments ([#200241](https://github.com/pytorch/pytorch/pull/200241), [#201469](https://github.com/pytorch/pytorch/pull/201469), [#204567](https://github.com/pytorch/pytorch/pull/204567))
- Fix the `remove_identity` pass leaving an `nn.Identity` registered under several names ([#196979](https://github.com/pytorch/pytorch/pull/196979))

## Dynamo

- Fix stale graphs from missing guards on dict truthiness, shadowed submodules, reused hook addresses, subclass methods, rebound code, new dict keys, constants and `caching_precompile` globals ([#202374](https://github.com/pytorch/pytorch/pull/202374), [#199212](https://github.com/pytorch/pytorch/pull/199212), [#202143](https://github.com/pytorch/pytorch/pull/202143), [#202891](https://github.com/pytorch/pytorch/pull/202891), [#198124](https://github.com/pytorch/pytorch/pull/198124), [#200472](https://github.com/pytorch/pytorch/pull/200472), [#201414](https://github.com/pytorch/pytorch/pull/201414), [#202154](https://github.com/pytorch/pytorch/pull/202154), [#204692](https://github.com/pytorch/pytorch/pull/204692), [#204502](https://github.com/pytorch/pytorch/pull/204502))

- Fix wrong branches for non-constant truthiness, `Tensor`/`SymInt` comparisons with `IntEnum` members, and `hasattr` on subclass methods ([#202375](https://github.com/pytorch/pytorch/pull/202375), [#204573](https://github.com/pytorch/pytorch/pull/204573), [#203394](https://github.com/pytorch/pytorch/pull/203394))

- Fix `TorchFunctionMode` support: `has_torch_function*`, `handle_torch_function`, and modes applied twice ([#196053](https://github.com/pytorch/pytorch/pull/196053), [#196055](https://github.com/pytorch/pytorch/pull/196055), [#196056](https://github.com/pytorch/pytorch/pull/196056))

- Match eager Python results for `functools.wraps`, container subclasses, `deque`, `copy`, `itertools`, `dict` and `OrderedDict`, `repr()`, class keywords such as `metaclass=`, and NumPy `quantile` ([#201518](https://github.com/pytorch/pytorch/pull/201518), [#199358](https://github.com/pytorch/pytorch/pull/199358), [#200528](https://github.com/pytorch/pytorch/pull/200528), [#198857](https://github.com/pytorch/pytorch/pull/198857), [#199881](https://github.com/pytorch/pytorch/pull/199881), [#203085](https://github.com/pytorch/pytorch/pull/203085), [#202136](https://github.com/pytorch/pytorch/pull/202136), [#201609](https://github.com/pytorch/pytorch/pull/201609), [#201180](https://github.com/pytorch/pytorch/pull/201180), [#202221](https://github.com/pytorch/pytorch/pull/202221), [#203426](https://github.com/pytorch/pytorch/pull/203426), [#205725](https://github.com/pytorch/pytorch/pull/205725), [#205729](https://github.com/pytorch/pytorch/pull/205729), [#205737](https://github.com/pytorch/pytorch/pull/205737), [#202285](https://github.com/pytorch/pytorch/pull/202285), [#202276](https://github.com/pytorch/pytorch/pull/202276), [#201608](https://github.com/pytorch/pytorch/pull/201608), [#200557](https://github.com/pytorch/pytorch/pull/200557), [#200601](https://github.com/pytorch/pytorch/pull/200601), [#204052](https://github.com/pytorch/pytorch/pull/204052), [#200529](https://github.com/pytorch/pytorch/pull/200529), [#200001](https://github.com/pytorch/pytorch/pull/200001), [#200003](https://github.com/pytorch/pytorch/pull/200003), [#205724](https://github.com/pytorch/pytorch/pull/205724), [#202150](https://github.com/pytorch/pytorch/pull/202150))
  <!-- REVIEW: #205724 not reproduced: class definitions in compiled code still raise `Invalid call to __build_class__` on 2.15 and 2.16; which code reaches it? -->

- Raise eager's exceptions instead of graph breaking or crashing on invalid builtin calls such as `int(x, base)`, `range(0, 1, 0)`, `setattr` on read-only attributes, or `C(42)` without `__init__` ([#203147](https://github.com/pytorch/pytorch/pull/203147), [#203084](https://github.com/pytorch/pytorch/pull/203084), [#203515](https://github.com/pytorch/pytorch/pull/203515), [#205719](https://github.com/pytorch/pytorch/pull/205719), [#205739](https://github.com/pytorch/pytorch/pull/205739), [#205992](https://github.com/pytorch/pytorch/pull/205992), [#205505](https://github.com/pytorch/pytorch/pull/205505), [#199247](https://github.com/pytorch/pytorch/pull/199247), [#195626](https://github.com/pytorch/pytorch/pull/195626), [#204489](https://github.com/pytorch/pytorch/pull/204489), [#193844](https://github.com/pytorch/pytorch/pull/193844), [#201925](https://github.com/pytorch/pytorch/pull/201925), [#205721](https://github.com/pytorch/pytorch/pull/205721))

- Fix `torch.full` with a tensor `fill_value`: wrong inferred dtype, and accepting tensors eager rejects ([#199433](https://github.com/pytorch/pytorch/pull/199433), [#200766](https://github.com/pytorch/pytorch/pull/200766))

- Fix crashes with `Enum`, `lru_cache`, generators, symbolic `__bool__`, new `nn.Parameter`s, long functions, `out=` keywords, `bool(compiled_model)` and `aot_compile` ([#199043](https://github.com/pytorch/pytorch/pull/199043), [#200361](https://github.com/pytorch/pytorch/pull/200361), [#199950](https://github.com/pytorch/pytorch/pull/199950), [#198103](https://github.com/pytorch/pytorch/pull/198103), [#201070](https://github.com/pytorch/pytorch/pull/201070), [#201565](https://github.com/pytorch/pytorch/pull/201565), [#202286](https://github.com/pytorch/pytorch/pull/202286), [#203642](https://github.com/pytorch/pytorch/pull/203642), [#203507](https://github.com/pytorch/pytorch/pull/203507), [#205696](https://github.com/pytorch/pytorch/pull/205696), [#205727](https://github.com/pytorch/pytorch/pull/205727), [#204231](https://github.com/pytorch/pytorch/pull/204231), [#202287](https://github.com/pytorch/pytorch/pull/202287), [#202376](https://github.com/pytorch/pytorch/pull/202376), [#205173](https://github.com/pytorch/pytorch/pull/205173), [#204639](https://github.com/pytorch/pytorch/pull/204639), [#199342](https://github.com/pytorch/pytorch/pull/199342), [#199599](https://github.com/pytorch/pytorch/pull/199599), [#204124](https://github.com/pytorch/pytorch/pull/204124), [#196323](https://github.com/pytorch/pytorch/pull/196323))

- Fix resuming after graph breaks on Python 3.13 and 3.14 ([#206341](https://github.com/pytorch/pytorch/pull/206341), [#204236](https://github.com/pytorch/pytorch/pull/204236))

- Fix streams and devices: `synchronize(None)` crashes, `torch.cuda.synchronize()` using device 0, out-of-tree `current_stream()`, wrong-device streams, stream subclasses and stale stream objects ([#200556](https://github.com/pytorch/pytorch/pull/200556), [#192970](https://github.com/pytorch/pytorch/pull/192970), [#201619](https://github.com/pytorch/pytorch/pull/201619), [#188406](https://github.com/pytorch/pytorch/pull/188406), [#197384](https://github.com/pytorch/pytorch/pull/197384), [#199407](https://github.com/pytorch/pytorch/pull/199407))
  <!-- REVIEW: #199407 names no user-visible symptom; confirm or move to not user facing. -->

- Fix `config.patch()` leaving unset keys overridden and Dynamo overwriting `torch._inductor.config.deterministic` ([#205211](https://github.com/pytorch/pytorch/pull/205211), [#198572](https://github.com/pytorch/pytorch/pull/198572))

- Fix memory leaks that kept tensors and tracing state alive after compilation, including nested `torch.compile` ([#205098](https://github.com/pytorch/pytorch/pull/205098), [#200970](https://github.com/pytorch/pytorch/pull/200970))

- Fix wrong gradients from a dropped custom `jvp` of an `autograd.Function` and from compiled autograd with `None` gradients ([#193277](https://github.com/pytorch/pytorch/pull/193277), [#201427](https://github.com/pytorch/pytorch/pull/201427))

- Fix `torch.compiler.is_compiling()` and `is_exporting()` returning `True` in every thread, and guard-evaluation races and crashes ([#202198](https://github.com/pytorch/pytorch/pull/202198), [#199820](https://github.com/pytorch/pytorch/pull/199820), [#201685](https://github.com/pytorch/pytorch/pull/201685))

- Fix wrong source locations in graph-break messages and spurious warnings ([#199827](https://github.com/pytorch/pytorch/pull/199827), [#199357](https://github.com/pytorch/pytorch/pull/199357), [#203206](https://github.com/pytorch/pytorch/pull/203206), [#202949](https://github.com/pytorch/pytorch/pull/202949))

- Run `weakref.finalize` registry calls eagerly; under `fullgraph=True` they now raise `Unsupported` ([#202149](https://github.com/pytorch/pytorch/pull/202149))
  <!-- REVIEW: fullgraph=True now rejects weakref.finalize methods that used to trace; BC note? (not run) -->

- Fix precompile artifacts breaking other threads, failing to capture or load (custom ops, graph breaks), missing frames, and never recording CUDA graphs ([#198557](https://github.com/pytorch/pytorch/pull/198557), [#202258](https://github.com/pytorch/pytorch/pull/202258), [#206374](https://github.com/pytorch/pytorch/pull/206374), [#200823](https://github.com/pytorch/pytorch/pull/200823), [#200832](https://github.com/pytorch/pytorch/pull/200832), [#202255](https://github.com/pytorch/pytorch/pull/202255), [#202257](https://github.com/pytorch/pytorch/pull/202257), [#204619](https://github.com/pytorch/pytorch/pull/204619))
  <!-- REVIEW: after #204619, serving loops that keep outputs must clone them or call cudagraph_mark_step_begin(); BC note? -->

- Fix tracing hanging under a fake default process group ([#202253](https://github.com/pytorch/pytorch/pull/202253))

- Fix wrong results, crashes and recompiles with experimental `nested_graph_breaks=True` ([#199218](https://github.com/pytorch/pytorch/pull/199218), [#199603](https://github.com/pytorch/pytorch/pull/199603), [#199600](https://github.com/pytorch/pytorch/pull/199600), [#202155](https://github.com/pytorch/pytorch/pull/202155), [#202153](https://github.com/pytorch/pytorch/pull/202153), [#200437](https://github.com/pytorch/pytorch/pull/200437))

- Fix `torch.compiler.nested_compile_region` reusing one compiled region inside and outside `torch.autocast`, which gave wrong dtypes and gradients ([#207152](https://github.com/pytorch/pytorch/pull/207152))

## Inductor

- Fix wrong results from `addmm`/`baddbmm` with NaN bias and `beta=0` or non-default `alpha`/`beta`, and `addmm` failing with `out_dtype` ([#196600](https://github.com/pytorch/pytorch/pull/196600), [#196588](https://github.com/pytorch/pytorch/pull/196588), [#199811](https://github.com/pytorch/pytorch/pull/199811), [#200194](https://github.com/pytorch/pytorch/pull/200194))

- Fix FlexAttention wrong GQA decoding results, nested captured-index backward errors, faults and compile failures on SM 10.x/12.x, and CPU crashes with view inputs ([#201328](https://github.com/pytorch/pytorch/pull/201328), [#201329](https://github.com/pytorch/pytorch/pull/201329), [#185916](https://github.com/pytorch/pytorch/pull/185916), [#200725](https://github.com/pytorch/pytorch/pull/200725), [#198228](https://github.com/pytorch/pytorch/pull/198228), [#202123](https://github.com/pytorch/pytorch/pull/202123), [#199540](https://github.com/pytorch/pytorch/pull/199540))

- Fix CUDA graph bugs under `mode="reduce-overhead"`, graph partitioning and `override_cudagraphs`: `NameError`s, CPU outputs moved to CUDA, cache-hit assertions, uninitialized `torch.cat` output and dropped input asserts ([#199171](https://github.com/pytorch/pytorch/pull/199171), [#199007](https://github.com/pytorch/pytorch/pull/199007), [#202857](https://github.com/pytorch/pytorch/pull/202857), [#206159](https://github.com/pytorch/pytorch/pull/206159), [#202419](https://github.com/pytorch/pytorch/pull/202419), [#202858](https://github.com/pytorch/pytorch/pull/202858), [#200865](https://github.com/pytorch/pytorch/pull/200865), [#203579](https://github.com/pytorch/pytorch/pull/203579))

- Fix user-defined Triton kernels losing `reset_to_zero`, `restore_value`, `maxnreg`, `ctas_per_cga` and helper `@triton.jit` options, and mishandling `NamedTuple` constexprs, defaulted parameters and aliased arguments ([#200358](https://github.com/pytorch/pytorch/pull/200358), [#199849](https://github.com/pytorch/pytorch/pull/199849), [#203285](https://github.com/pytorch/pytorch/pull/203285), [#190885](https://github.com/pytorch/pytorch/pull/190885), [#192531](https://github.com/pytorch/pytorch/pull/192531), [#204483](https://github.com/pytorch/pytorch/pull/204483), [#203282](https://github.com/pytorch/pytorch/pull/203282))

- Fix max-autotune errors and wrong picks with negative-offset views, extern fallbacks, MI300X epilogues, CUDA graph and XPU timings, and sample inputs ([#200911](https://github.com/pytorch/pytorch/pull/200911), [#205680](https://github.com/pytorch/pytorch/pull/205680), [#204152](https://github.com/pytorch/pytorch/pull/204152), [#200460](https://github.com/pytorch/pytorch/pull/200460), [#202521](https://github.com/pytorch/pytorch/pull/202521), [#201258](https://github.com/pytorch/pytorch/pull/201258), [#202161](https://github.com/pytorch/pytorch/pull/202161))

- Fix silently wrong results from mutation and aliasing: views read after a mutation, reinplacing, `inplace_buffers`, duplicate outputs, CPU scatter fusion, `torch.cat` view reuse and `resize` ([#198104](https://github.com/pytorch/pytorch/pull/198104), [#205354](https://github.com/pytorch/pytorch/pull/205354), [#205499](https://github.com/pytorch/pytorch/pull/205499), [#203433](https://github.com/pytorch/pytorch/pull/203433), [#203784](https://github.com/pytorch/pytorch/pull/203784), [#206294](https://github.com/pytorch/pytorch/pull/206294), [#204633](https://github.com/pytorch/pytorch/pull/204633))

- Fix numerical errors: Triton min-int floor division, truncated float64 constants, symbolic `torch.full`, scalar rounding, fp16 reductions, prologue NaNs and long-K `decompose_k` (new `triton.decompose_k_max_k_per_split`) ([#198598](https://github.com/pytorch/pytorch/pull/198598), [#203235](https://github.com/pytorch/pytorch/pull/203235), [#196571](https://github.com/pytorch/pytorch/pull/196571), [#203999](https://github.com/pytorch/pytorch/pull/203999), [#201713](https://github.com/pytorch/pytorch/pull/201713), [#207031](https://github.com/pytorch/pytorch/pull/207031), [#200073](https://github.com/pytorch/pytorch/pull/200073), [#205373](https://github.com/pytorch/pytorch/pull/205373), [#204894](https://github.com/pytorch/pytorch/pull/204894))

- Fix dynamic-shape compile failures in `ModularIndexing` (including a 2.15 regression), the pattern matcher, slices, persistent TMA matmul, `libdevice.floor`, `scan`/`map`, memory pools and FLOP estimation ([#204784](https://github.com/pytorch/pytorch/pull/204784), [#200418](https://github.com/pytorch/pytorch/pull/200418), [#200303](https://github.com/pytorch/pytorch/pull/200303), [#201763](https://github.com/pytorch/pytorch/pull/201763), [#201920](https://github.com/pytorch/pytorch/pull/201920), [#203406](https://github.com/pytorch/pytorch/pull/203406), [#205884](https://github.com/pytorch/pytorch/pull/205884), [#206148](https://github.com/pytorch/pytorch/pull/206148), [#201484](https://github.com/pytorch/pytorch/pull/201484), [#201510](https://github.com/pytorch/pytorch/pull/201510), [#200809](https://github.com/pytorch/pytorch/pull/200809), [#201054](https://github.com/pytorch/pytorch/pull/201054))

- Fix compile errors for positional-argument `add`/`sub`/`var`, 0-d `scatter`, zero-scale attention, tensorless `nested_compile_region`, `float8_e8m0fnu`, the `MultiheadAttention` fast path, grouped fp16 bitcasts and MPS `torch.roll` ([#200978](https://github.com/pytorch/pytorch/pull/200978), [#203564](https://github.com/pytorch/pytorch/pull/203564), [#200310](https://github.com/pytorch/pytorch/pull/200310), [#203330](https://github.com/pytorch/pytorch/pull/203330), [#201151](https://github.com/pytorch/pytorch/pull/201151), [#195817](https://github.com/pytorch/pytorch/pull/195817), [#202041](https://github.com/pytorch/pytorch/pull/202041), [#200463](https://github.com/pytorch/pytorch/pull/200463), [#206471](https://github.com/pytorch/pytorch/pull/206471))

- Raise eager's error for out-of-domain `binary_cross_entropy` inputs, and fix 0-d CPU tensors fused into GPU kernels ([#200512](https://github.com/pytorch/pytorch/pull/200512), [#203407](https://github.com/pytorch/pytorch/pull/203407))

- Fix C++ backend fusion errors, FP16/BF16 two-output reductions, GCC 15 on Apple M4, clang++ 21 headers and intermittent `cannot execute 'cc1plus'` ([#197155](https://github.com/pytorch/pytorch/pull/197155), [#196639](https://github.com/pytorch/pytorch/pull/196639), [#206139](https://github.com/pytorch/pytorch/pull/206139), [#200041](https://github.com/pytorch/pytorch/pull/200041), [#200061](https://github.com/pytorch/pytorch/pull/200061), [#204629](https://github.com/pytorch/pytorch/pull/204629))

- Fix races and wrong results with programmatic dependent launch (`triton.enable_pdl`) ([#199445](https://github.com/pytorch/pytorch/pull/199445), [#199404](https://github.com/pytorch/pytorch/pull/199404), [#199812](https://github.com/pytorch/pytorch/pull/199812), [#202140](https://github.com/pytorch/pytorch/pull/202140))

- Fix ROCm wrong results in CK `_scaled_mm`, `addmm` and conv-transpose, FlyDSL GEMM and negative-offset inputs, plus RDNA heuristics, dropped AMD compiler options and Origami overrides ([#202816](https://github.com/pytorch/pytorch/pull/202816), [#200195](https://github.com/pytorch/pytorch/pull/200195), [#201472](https://github.com/pytorch/pytorch/pull/201472), [#202203](https://github.com/pytorch/pytorch/pull/202203), [#196115](https://github.com/pytorch/pytorch/pull/196115), [#198349](https://github.com/pytorch/pytorch/pull/198349), [#198195](https://github.com/pytorch/pytorch/pull/198195), [#198194](https://github.com/pytorch/pytorch/pull/198194), [#201352](https://github.com/pytorch/pytorch/pull/201352), [#201282](https://github.com/pytorch/pytorch/pull/201282), [#203865](https://github.com/pytorch/pytorch/pull/203865))

- Fix NVGEMM, CuTeDSL, QuACK and CUTLASS GEMM failures on newer NVIDIA GPUs, oversized shared memory or tensor memory, and uncompilable Blackwell TMA configs ([#199514](https://github.com/pytorch/pytorch/pull/199514), [#201665](https://github.com/pytorch/pytorch/pull/201665), [#206035](https://github.com/pytorch/pytorch/pull/206035), [#199321](https://github.com/pytorch/pytorch/pull/199321), [#200710](https://github.com/pytorch/pytorch/pull/200710), [#205809](https://github.com/pytorch/pytorch/pull/205809), [#199309](https://github.com/pytorch/pytorch/pull/199309), [#201773](https://github.com/pytorch/pytorch/pull/201773), [#196769](https://github.com/pytorch/pytorch/pull/196769))
  <!-- REVIEW: #201773 (tensor-memory check) cites only an internal link; confirm its symptom. -->

- Follow `torch.backends.cudnn.conv.fp32_precision` for TF32 in Triton convolution templates ([#201774](https://github.com/pytorch/pytorch/pull/201774))

- Fix compiled `conv2d` backward `grad_input` strides differing from eager ([#198120](https://github.com/pytorch/pytorch/pull/198120))

- Fix wrong results from GEMM prologue fusion, `triton.multi_kernel` name reuse and `remove_noop_ops` at storage offsets ([#199329](https://github.com/pytorch/pytorch/pull/199329), [#200214](https://github.com/pytorch/pytorch/pull/200214), [#202409](https://github.com/pytorch/pytorch/pull/202409))

- Fix compiled graphs, gradients and frozen weights staying alive after compilation ([#200167](https://github.com/pytorch/pytorch/pull/200167), [#200103](https://github.com/pytorch/pytorch/pull/200103), [#200216](https://github.com/pytorch/pytorch/pull/200216))

- Fix corrupted gradients in `torch.cond` backward and autotuned subgraphs ([#192840](https://github.com/pytorch/pytorch/pull/192840))

- Fix `Input tensor must have contiguous last dimension` from compiled flash attention ([#202297](https://github.com/pytorch/pytorch/pull/202297))

- Fix `batch_linear_lhs` miscompiling around `as_strided` views and aliased outputs ([#202137](https://github.com/pytorch/pytorch/pull/202137), [#201534](https://github.com/pytorch/pytorch/pull/201534))

- Fix the `triton.native_matmul` lowering with `out_dtype`, `alpha=0` and mm/bmm fusion ([#204025](https://github.com/pytorch/pytorch/pull/204025))

- Fix the B2B GEMM pass using TF32, forcing FP16 outputs and failing with dynamic shapes ([#204697](https://github.com/pytorch/pytorch/pull/204697), [#189675](https://github.com/pytorch/pytorch/pull/189675))

- Fix reinplaced scatters running on the default stream instead of the current stream ([#205925](https://github.com/pytorch/pytorch/pull/205925))

- Fix collective bucketing accepting plans that create graph cycles ([#199485](https://github.com/pytorch/pytorch/pull/199485))

- Fix `Cubin file saved by TritonBundler not found` when rebuilding a static launcher ([#200459](https://github.com/pytorch/pytorch/pull/200459))

- Fix the FLOP counter and partitioned-scatter memory budget on XPU ([#197328](https://github.com/pytorch/pytorch/pull/197328), [#195533](https://github.com/pytorch/pytorch/pull/195533))

- Keep Inductor deterministic mode on after the first compiled frame; `torch.set_deterministic_debug_mode("warn")` and `"error"` now enable it ([#204320](https://github.com/pytorch/pytorch/pull/204320))
  <!-- REVIEW: Does the `set_deterministic_debug_mode` change need a bc breaking entry? -->

- Fix split scans (such as a long-row `cumsum`) failing to compile in Triton with int64 indexing ([#206669](https://github.com/pytorch/pytorch/pull/206669))

- Fix out-of-bounds `as_strided` in compile-time autotuning with unbacked symbols by giving related size hints consistent values ([#200904](https://github.com/pytorch/pytorch/pull/200904))

- Fix the reinplacing pass analyzing later candidates with stale aliasing and layout metadata ([#205353](https://github.com/pytorch/pytorch/pull/205353))

- Cap the number of dynamic-shape sub-kernels per combo kernel, fixing `RecursionError` and very long compiles for large dynamic `torch.cat` ([#205934](https://github.com/pytorch/pytorch/pull/205934))

## Ahead-Of-Time Inductor (AOTI)

- Fix wrong results from constant folding of non-contiguous views, bad weights after a failed fold, and `swap_constant_buffer` stalls ([#199817](https://github.com/pytorch/pytorch/pull/199817), [#202479](https://github.com/pytorch/pytorch/pull/202479), [#201827](https://github.com/pytorch/pytorch/pull/201827))
- Fix runtime heap corruption on concurrent loads, a `while_loop` segfault, a fallback-kernel memory leak, and `dlclose()` with live threads ([#201261](https://github.com/pytorch/pytorch/pull/201261), [#205730](https://github.com/pytorch/pytorch/pull/205730), [#201267](https://github.com/pytorch/pytorch/pull/201267), [#204491](https://github.com/pytorch/pytorch/pull/204491))
- Fix AOTInductor compile failures from device-side asserts during autotuning, `Precomputed grid not found`, shared kernel names and stale lazy-autotune wrappers ([#202931](https://github.com/pytorch/pytorch/pull/202931), [#203016](https://github.com/pytorch/pytorch/pull/203016), [#199627](https://github.com/pytorch/pytorch/pull/199627), [#203025](https://github.com/pytorch/pytorch/pull/203025))
- Fix C++ wrapper build errors with TMA descriptors on CUDA 13, descriptor scratch memory, `embed_kernel_binary=True`, and custom ops returning `Tensor[]?` ([#200323](https://github.com/pytorch/pytorch/pull/200323), [#187573](https://github.com/pytorch/pytorch/pull/187573), [#205876](https://github.com/pytorch/pytorch/pull/205876), [#204264](https://github.com/pytorch/pytorch/pull/204264))
- Fix stable ABI view ops returning a copy for tensors with the conjugate or negative bit set ([#202917](https://github.com/pytorch/pytorch/pull/202917), [#202921](https://github.com/pytorch/pytorch/pull/202921))
- Fix AOTInductor loading on macOS, temp-dir leaks on Windows, and a needless `libgomp` dependency on Linux ([#201698](https://github.com/pytorch/pytorch/pull/201698), [#205829](https://github.com/pytorch/pytorch/pull/205829), [#202902](https://github.com/pytorch/pytorch/pull/202902))

## Export

- Fix exported `no_grad` and `autocast` regions: grad mode leaking after an exception, dropped `no_grad` around `torch.cond`, and `SpecViolationError` on save or load ([#202898](https://github.com/pytorch/pytorch/pull/202898), [#202991](https://github.com/pytorch/pytorch/pull/202991), [#202925](https://github.com/pytorch/pytorch/pull/202925))
- Fix `torch.export.save` and `load` for `SymBool` inputs and outputs, empty outputs, and custom ops returning a tensor plus a bool or `SymInt` ([#187391](https://github.com/pytorch/pytorch/pull/187391), [#198724](https://github.com/pytorch/pytorch/pull/198724), [#205628](https://github.com/pytorch/pytorch/pull/205628))
- Fix exported programs that use `torch.vmap` or `torch.func.jvp` ([#202929](https://github.com/pytorch/pytorch/pull/202929))
- Fix `torch.export.unflatten` raising `AttributeError` after subgraph deduplication ([#199093](https://github.com/pytorch/pytorch/pull/199093))
- Fix `run_decompositions` removing global fake-tensor rules ([#184052](https://github.com/pytorch/pytorch/pull/184052))
- Fix `torch.export` and `torch.compile` pinning inherited fp32 precision settings ([#201843](https://github.com/pytorch/pytorch/pull/201843))
- Fix export of `torch.autocast` blocks in strict mode and inside `torch.cond` when only the autocast makes input dtypes match ([#205172](https://github.com/pytorch/pytorch/pull/205172))

## AOTDispatcher

- Fix `torch.cond` accepting a branch output that aliases an input when the branch mutates an operand; it now raises the usual aliasing error ([#201809](https://github.com/pytorch/pytorch/pull/201809))
- Fix min-cut partitioner failures with `compile_on_one_rank`, activation memory budgets, selective checkpointing, and checkpointed code that simplifies away ([#200822](https://github.com/pytorch/pytorch/pull/200822), [#201245](https://github.com/pytorch/pytorch/pull/201245), [#199629](https://github.com/pytorch/pytorch/pull/199629))
- Fix joint tracing and cache misses for nested `torch.compiler.nested_compile_region` subgraphs ([#192841](https://github.com/pytorch/pytorch/pull/192841), [#192842](https://github.com/pytorch/pytorch/pull/192842))
- Fix `misaligned address` crashes in training graphs with effectful ops ([#201731](https://github.com/pytorch/pytorch/pull/201731))
- Fix loaded compiled artifacts packing saved tensors twice under inlined saved tensors hooks ([#200551](https://github.com/pytorch/pytorch/pull/200551))

## Composability

- Fix compiled `softshrink`, `native_dropout_backward` and `multi_margin_loss` decompositions to match eager ([#200802](https://github.com/pytorch/pytorch/pull/200802), [#200642](https://github.com/pytorch/pytorch/pull/200642), [#204638](https://github.com/pytorch/pytorch/pull/204638))
- Fix wrong strides from the `nn.TransformerEncoderLayer` fast-path meta kernel and an `AttributeError` in `_weight_int4pack_mm` on plain meta tensors ([#194044](https://github.com/pytorch/pytorch/pull/194044), [#200662](https://github.com/pytorch/pytorch/pull/200662))
- Treat `uint8` indices as masks and reject `int8` indices with `IndexError` in fake/meta `index` and `index_put` ([#201374](https://github.com/pytorch/pytorch/pull/201374))
- Fix `torch.library.custom_op` and `register_kernel` with several `device_types` running the last device's kernel everywhere ([#202566](https://github.com/pytorch/pytorch/pull/202566))
- Fix `torch.compile(dynamic=True)` crashes in `scatter`/`scatter_add` with `out=` and in `squeeze_(dim)` ([#194611](https://github.com/pytorch/pytorch/pull/194611), [#202603](https://github.com/pytorch/pytorch/pull/202603))
- Raise `NotImplementedError` in compiled `torch.rand`, `rand_like` and `uniform_` for integer, `bool` and float8 dtypes, as eager does ([#202359](https://github.com/pytorch/pytorch/pull/202359))
- Fix `make_fx` of `run_and_save_rng_state` on out-of-tree backends, and fake tracing on `xpu`/`mps` in builds without them ([#205635](https://github.com/pytorch/pytorch/pull/205635), [#203200](https://github.com/pytorch/pytorch/pull/203200))
- Fix `storage_offset()` returning 0 for tensors made symbolic by `resize_` or `_make_wrapper_subclass` ([#199565](https://github.com/pytorch/pytorch/pull/199565))
- Make `copy.copy` of `OpOverload`, `OpOverloadPacket` and `HigherOrderOperator` return the operator itself, like `copy.deepcopy` ([#200954](https://github.com/pytorch/pytorch/pull/200954))
- Fix FakeTensor shape inference for the `log_sigmoid_forward` buffer on MPS and out-of-tree (PrivateUse1) backends, which made `torch.compile` and export fail with `MetadataMismatchError ... Shapes torch.Size([0]) and torch.Size([4]) are not equal!` ([#197530](https://github.com/pytorch/pytorch/pull/197530))

## Quantization

- Fix `torch.equal` overreading `quint2x4` storage ([#204046](https://github.com/pytorch/pytorch/pull/204046))

- Fix `torch.float8_e8m0fnu` casts rounding some float32 subnormals up to 2^-126 ([#204208](https://github.com/pytorch/pytorch/pull/204208))
  <!-- REVIEW: Numerics change; promote to bc breaking? -->

## Foreach

- Support unsigned integer dtypes in CUDA `_foreach_copy_`, and fix a segfault in `_foreach_copy` with mismatched list lengths and in-place foreach ops on complex inputs under `torch.compile` ([#199172](https://github.com/pytorch/pytorch/pull/199172), [#196085](https://github.com/pytorch/pytorch/pull/196085), [#201839](https://github.com/pytorch/pytorch/pull/201839))

## ONNX

- Fix `torch.onnx.export(..., dynamo=True)` emitting invalid models for int32 quantization and boolean `add`, and raising `UnicodeEncodeError` with `verbose=True` ([#200180](https://github.com/pytorch/pytorch/pull/200180), [#203941](https://github.com/pytorch/pytorch/pull/203941), [#199522](https://github.com/pytorch/pytorch/pull/199522))

## C++ Frontend

- Fix `cpp_extension.load()` on `.cu` sources on Windows with CUDA 13 ([#188761](https://github.com/pytorch/pytorch/pull/188761))
- Fix link errors for `at::meta::` functions of in-place ops such as `at::meta::relu_` ([#201651](https://github.com/pytorch/pytorch/pull/201651))

## Build Frontend

- Fix `import torch` on Windows failing on a stray or broken DLL in `torch\lib` ([#202206](https://github.com/pytorch/pytorch/pull/202206), [#203663](https://github.com/pytorch/pytorch/pull/203663))

- Re-enable FBGEMM in Windows x64 builds, restoring the `x86` and `fbgemm` quantized engines ([#198490](https://github.com/pytorch/pytorch/pull/198490))
  <!-- REVIEW: unverified on Windows; check `supported_engines` in the 2.16 wheels. -->

- Fix `build_ext -j` producing empty C++ extensions ([#192251](https://github.com/pytorch/pytorch/pull/192251))

- Fix source builds with GCC 15.1/15.2 on AArch64 SVE, GCC 16.1, musl libc, and `USE_ITT=ON` without ITT ([#203547](https://github.com/pytorch/pytorch/pull/203547), [#204093](https://github.com/pytorch/pytorch/pull/204093), [#203668](https://github.com/pytorch/pytorch/pull/203668), [#205118](https://github.com/pytorch/pytorch/pull/205118))

- Fix `torch.__config__.show()` reporting GCC 4.2 for Clang builds ([#204479](https://github.com/pytorch/pytorch/pull/204479))

## Release Engineering

- Fix `pip check` rejecting `nvidia-cusparselt-cu13` after installing the Linux aarch64 CUDA wheels ([#202090](https://github.com/pytorch/pytorch/pull/202090))

- Move the CUDA 13.4 wheels to 13.4.3 and pin cuBLAS 13.4.3.11 in the CUDA 13.2 wheels, fixing wrong results in emulated and grouped GEMMs ([#203545](https://github.com/pytorch/pytorch/pull/203545))
  <!-- REVIEW: CUDA 13.4 Linux wheels keep `nvidia-cublas>=13.7.0.27,<=13.8.1.7`; do they get the fix? -->

- Update MKL to 2026.2.0 in x86 wheels, fixing `torch.linalg.svd` raising `LinAlgError` on clustered singular values ([#203059](https://github.com/pytorch/pytorch/pull/203059))

## CUDA

- Fix int32 overflow in `adaptive_max_pool2d`, `max_pool3d`, `sort`, `topk` and memory-efficient attention ([#198496](https://github.com/pytorch/pytorch/pull/198496), [#202360](https://github.com/pytorch/pytorch/pull/202360), [#197470](https://github.com/pytorch/pytorch/pull/197470), [#203345](https://github.com/pytorch/pytorch/pull/203345))
- Fix wrong results with some strides in `index_put_`, `embedding(max_norm=...)` and `adaptive_avg_pool2d` ([#203889](https://github.com/pytorch/pytorch/pull/203889), [#203890](https://github.com/pytorch/pytorch/pull/203890), [#203891](https://github.com/pytorch/pytorch/pull/203891))
- Fix races in `nn.Embedding` and memory-efficient attention backward, and out-of-bounds reads in masked softmax backward, `im2col`, `vol2col` and depthwise `conv3d` ([#199569](https://github.com/pytorch/pytorch/pull/199569), [#199775](https://github.com/pytorch/pytorch/pull/199775), [#203045](https://github.com/pytorch/pytorch/pull/203045), [#203141](https://github.com/pytorch/pytorch/pull/203141))
- Fix `dropout` reusing random numbers in the next random op; seeded masks change ([#202606](https://github.com/pytorch/pytorch/pull/202606))
- Fix half/bfloat16 `index_add_` and `scatter_add_` turning adjacent `-0.0` into `+0.0` ([#203243](https://github.com/pytorch/pytorch/pull/203243))
- Raise `NotImplementedError` instead of wrong results when mixing `float4_e2m1fn_x2` with other dtypes ([#205864](https://github.com/pytorch/pytorch/pull/205864))
- Fix crashes in `split_with_sizes_copy`, `avg_pool2d` backward, `CTCLoss` and int4 matmul on pre-sm_80 GPUs ([#199732](https://github.com/pytorch/pytorch/pull/199732), [#200164](https://github.com/pytorch/pytorch/pull/200164), [#195870](https://github.com/pytorch/pytorch/pull/195870), [#195697](https://github.com/pytorch/pytorch/pull/195697))
- Fix `get_device_properties(i)` clock rates reading the current device, and `c10::Event` destruction creating a CUDA context ([#199969](https://github.com/pytorch/pytorch/pull/199969), [#204542](https://github.com/pytorch/pytorch/pull/204542))
- Fix CUDA graph capture with conditional nodes, lazy RNG init and allocator frees ([#201639](https://github.com/pytorch/pytorch/pull/201639), [#193993](https://github.com/pytorch/pytorch/pull/193993), [#206113](https://github.com/pytorch/pytorch/pull/206113), [#206114](https://github.com/pytorch/pytorch/pull/206114), [#176657](https://github.com/pytorch/pytorch/pull/176657))
- Fix a GIL deadlock with custom `MemPool` allocators, green-context stream races, incomplete per-pool snapshots, and `c10::GetAllocator(kCUDA)` ignoring pluggable allocators ([#199637](https://github.com/pytorch/pytorch/pull/199637), [#199129](https://github.com/pytorch/pytorch/pull/199129), [#199845](https://github.com/pytorch/pytorch/pull/199845), [#205269](https://github.com/pytorch/pytorch/pull/205269))
- Fix CUDA IPC hangs during `ipc_collect()` and import of expandable-segment tensors ([#202131](https://github.com/pytorch/pytorch/pull/202131), [#199985](https://github.com/pytorch/pytorch/pull/199985))
- Fix CuTeDSL kernel overrides not registering with CuTeDSL 4.8.1 ([#201442](https://github.com/pytorch/pytorch/pull/201442))

## cuDNN

- Fix cuDNN RNNs running in float16 under bfloat16 `autocast`, and illegal memory accesses for `torch.cudnn_convolution` inputs under 3 dimensions ([#200697](https://github.com/pytorch/pytorch/pull/200697), [#201058](https://github.com/pytorch/pytorch/pull/201058))
- Fall back from cuDNN SDPA on SM 10.7 GPUs with cuDNN older than 9.25 ([#201650](https://github.com/pytorch/pytorch/pull/201650))

## CPU (x86)

- Fix overflow in MKLDNN bf16/fp16 `zero_()` and wrong subnormals in CPU flash attention's `exp` ([#204364](https://github.com/pytorch/pytorch/pull/204364), [#197785](https://github.com/pytorch/pytorch/pull/197785))
- Fix wrong results from the first parallel unary op (`sqrt`, `cos`, `exp`, ...) in a process, caused by a race in oneMKL initialization ([#207399](https://github.com/pytorch/pytorch/pull/207399))

## CPU (AArch64)

- Fix bf16/fp16 rounding errors in vectorized FMA (NEON, SVE, some x86 paths) and AArch64 `reciprocal` and `rsqrt`; last bits of results may change ([#204074](https://github.com/pytorch/pytorch/pull/204074), [#203940](https://github.com/pytorch/pytorch/pull/203940))

## MPS

- Fix MPS numerics and NaN propagation in complex math, special functions, activations, pooling and `Adam` ([#200736](https://github.com/pytorch/pytorch/pull/200736), [#200900](https://github.com/pytorch/pytorch/pull/200900), [#200902](https://github.com/pytorch/pytorch/pull/200902), [#201093](https://github.com/pytorch/pytorch/pull/201093), [#200267](https://github.com/pytorch/pytorch/pull/200267), [#193394](https://github.com/pytorch/pytorch/pull/193394), [#200929](https://github.com/pytorch/pytorch/pull/200929), [#200928](https://github.com/pytorch/pytorch/pull/200928), [#200952](https://github.com/pytorch/pytorch/pull/200952), [#202897](https://github.com/pytorch/pytorch/pull/202897), [#202904](https://github.com/pytorch/pytorch/pull/202904), [#202381](https://github.com/pytorch/pytorch/pull/202381), [#201756](https://github.com/pytorch/pytorch/pull/201756), [#202890](https://github.com/pytorch/pytorch/pull/202890))
- Fix wrong MPS results in convolutions, pooling, interpolation, `cumsum`, `ctc_loss`, `mv`, `unique_consecutive` and ops on huge tensors ([#193577](https://github.com/pytorch/pytorch/pull/193577), [#206032](https://github.com/pytorch/pytorch/pull/206032), [#206266](https://github.com/pytorch/pytorch/pull/206266), [#201750](https://github.com/pytorch/pytorch/pull/201750), [#202012](https://github.com/pytorch/pytorch/pull/202012), [#202879](https://github.com/pytorch/pytorch/pull/202879), [#203360](https://github.com/pytorch/pytorch/pull/203360), [#202223](https://github.com/pytorch/pytorch/pull/202223), [#202539](https://github.com/pytorch/pytorch/pull/202539), [#202743](https://github.com/pytorch/pytorch/pull/202743), [#203591](https://github.com/pytorch/pytorch/pull/203591), [#203937](https://github.com/pytorch/pytorch/pull/203937))
- Raise clear MPS errors for out-of-memory, invalid BCE inputs and unsupported dtypes ([#200398](https://github.com/pytorch/pytorch/pull/200398), [#201437](https://github.com/pytorch/pytorch/pull/201437), [#201631](https://github.com/pytorch/pytorch/pull/201631), [#205718](https://github.com/pytorch/pytorch/pull/205718), [#191805](https://github.com/pytorch/pytorch/pull/191805), [#206515](https://github.com/pytorch/pytorch/pull/206515))
- Fix MPS copies into unaligned views, a NumPy copy deadlock, and cache key collisions ([#189967](https://github.com/pytorch/pytorch/pull/189967), [#200648](https://github.com/pytorch/pytorch/pull/200648), [#200052](https://github.com/pytorch/pytorch/pull/200052), [#187327](https://github.com/pytorch/pytorch/pull/187327))
- Fix `torch.compile` failures and wrong results on MPS ([#199767](https://github.com/pytorch/pytorch/pull/199767), [#200263](https://github.com/pytorch/pytorch/pull/200263), [#200559](https://github.com/pytorch/pytorch/pull/200559), [#206922](https://github.com/pytorch/pytorch/pull/206922), [#201460](https://github.com/pytorch/pytorch/pull/201460), [#201580](https://github.com/pytorch/pytorch/pull/201580), [#202422](https://github.com/pytorch/pytorch/pull/202422), [#202211](https://github.com/pytorch/pytorch/pull/202211), [#202423](https://github.com/pytorch/pytorch/pull/202423))
- Make MPS available on virtualized Apple GPUs, such as GitHub-hosted macOS runners, which were skipped with the warning `Skipping device ... that does not support Metal 2.0` ([#202928](https://github.com/pytorch/pytorch/pull/202928))

## ROCm

- Fix CK attention: wrong causal results with unequal query/key lengths, dropout backward failing with `expected scalar type UInt64 but found Long`, gfx950 flash backward errors, and varlen ignoring `seqused_k` ([#204400](https://github.com/pytorch/pytorch/pull/204400), [#204756](https://github.com/pytorch/pytorch/pull/204756), [#202097](https://github.com/pytorch/pytorch/pull/202097), [#200717](https://github.com/pytorch/pytorch/pull/200717))
- Fix SDPA backward rejecting head dims above 192 on gfx1200 ([#198619](https://github.com/pytorch/pytorch/pull/198619))
- Fix wrong CK GEMM results before gfx950 ([#203869](https://github.com/pytorch/pytorch/pull/203869)) and a CK `torch._grouped_mm` segfault ([#200375](https://github.com/pytorch/pytorch/pull/200375))
- Fix hipBLASLt split-K GEMM hangs on new handles ([#203854](https://github.com/pytorch/pytorch/pull/203854))
- Fix size-dependent results from mixed-dtype ops such as `x_bf16.add_(y_f32)` ([#202782](https://github.com/pytorch/pytorch/pull/202782))
- Fix `sort` and `argsort` failing on expanded bool tensors ([#202517](https://github.com/pytorch/pytorch/pull/202517))
- Fix MIOpen convolutions failing under graph capture or with large workspaces, and `ctc_loss` NaN gradients ([#201481](https://github.com/pytorch/pytorch/pull/201481), [#205528](https://github.com/pytorch/pytorch/pull/205528), [#202538](https://github.com/pytorch/pytorch/pull/202538))
- Fix TunableOp failing on GPUs hipBLASLt does not support, such as gfx103X ([#200850](https://github.com/pytorch/pytorch/pull/200850))
- Fix `torch.cuda.device_count()` returning 0 for GPU UUIDs in `HIP_VISIBLE_DEVICES` ([#202811](https://github.com/pytorch/pytorch/pull/202811))
- Fix `torch.cuda.power_draw()` returning watts instead of the documented milliwatts ([#197553](https://github.com/pytorch/pytorch/pull/197553))
- Fix `torch::cuda::is_available()` in Windows LibTorch and `at::cuda::getDeviceFromPtr` on host pointers ([#201445](https://github.com/pytorch/pytorch/pull/201445), [#198678](https://github.com/pytorch/pytorch/pull/198678))
- Fix a profiler segfault at exit and missing kernel events in short sessions ([#202665](https://github.com/pytorch/pytorch/pull/202665), [#202758](https://github.com/pytorch/pytorch/pull/202758))
- Fix `torch.utils.cpp_extension` builds on Windows, with ROCm in `/usr`, and with libhipcxx ([#194641](https://github.com/pytorch/pytorch/pull/194641), [#199665](https://github.com/pytorch/pytorch/pull/199665), [#202503](https://github.com/pytorch/pytorch/pull/202503), [#202518](https://github.com/pytorch/pytorch/pull/202518), [#206478](https://github.com/pytorch/pytorch/pull/206478))
- Fix `file_system` sharing in `torch.multiprocessing` and expandable-segment IPC ([#204661](https://github.com/pytorch/pytorch/pull/204661), [#205966](https://github.com/pytorch/pytorch/pull/205966))
- With `torch.backends.cuda.preferred_blas_library("ck")` on ROCm, hand GEMMs that CK cannot run to the default BLAS backend instead of raising `device_gemm ... does not support this GEMM problem`, honor `beta` in `addmm`/`baddbmm` (the bias was dropped), enable fp16 on gfx9, and stop fp16 and fp64 GEMMs returning uninitialized memory ([#202096](https://github.com/pytorch/pytorch/pull/202096))
- On ROCm, re-check on every call whether `addmm` may use hipBLASLt, so switching the preferred BLAS backend at runtime takes effect ([#202594](https://github.com/pytorch/pytorch/pull/202594))

## XPU

- Fix telemetry APIs reading another device, `mem_get_info` over-reporting free memory, and a `device_count()` race ([#198337](https://github.com/pytorch/pytorch/pull/198337), [#198369](https://github.com/pytorch/pytorch/pull/198369), [#198400](https://github.com/pytorch/pytorch/pull/198400), [#204780](https://github.com/pytorch/pytorch/pull/204780), [#205104](https://github.com/pytorch/pytorch/pull/205104), [#203563](https://github.com/pytorch/pytorch/pull/203563))
- Fix low/high-priority stream errors, concurrent graph captures sharing RNG offsets, nested `use_mem_pool()`, and cross-device `Event.elapsed_time` ([#204552](https://github.com/pytorch/pytorch/pull/204552), [#204563](https://github.com/pytorch/pytorch/pull/204563), [#190988](https://github.com/pytorch/pytorch/pull/190988), [#201820](https://github.com/pytorch/pytorch/pull/201820), [#203160](https://github.com/pytorch/pytorch/pull/203160))
- Fix spurious OOMs with `expandable_segments:True` on some GPUs ([#204026](https://github.com/pytorch/pytorch/pull/204026))
- Fix `FakeTensorMode` without an XPU device, `at::from_blob` on pinned memory and `torch.from_dlpack(x, device=x.device)` ([#204255](https://github.com/pytorch/pytorch/pull/204255), [#206921](https://github.com/pytorch/pytorch/pull/206921), [#178768](https://github.com/pytorch/pytorch/pull/178768))
- Fix NaNs in SDPA, FlexAttention backward with mixed dtypes under autocast, and `grouped_mm` with empty groups ([#204773](https://github.com/pytorch/pytorch/pull/204773), [#200594](https://github.com/pytorch/pytorch/pull/200594), [#205611](https://github.com/pytorch/pytorch/pull/205611))
- Fix int4 weight-only matmul with non-contiguous inputs, sparse COO `mul`, fp16 `layer_norm` backward overflow, and CSR and `triangular_solve` `out=` ([#201722](https://github.com/pytorch/pytorch/pull/201722), [#205300](https://github.com/pytorch/pytorch/pull/205300), [#206469](https://github.com/pytorch/pytorch/pull/206469), [#198639](https://github.com/pytorch/pytorch/pull/198639))
- Fix Inductor's static launcher leaking kernels and hanging on kernels exceeding shared local memory ([#200890](https://github.com/pytorch/pytorch/pull/200890), [#201824](https://github.com/pytorch/pytorch/pull/201824))
- Fix NaNs and `DEVICE_LOST` on pre-Battlemage GPUs and `DLL load failed` in venvs on Windows ([#202188](https://github.com/pytorch/pytorch/pull/202188), [#205808](https://github.com/pytorch/pytorch/pull/205808))
- Fix `cpp_extension` SYCL builds with open-source DPC++ ([#203068](https://github.com/pytorch/pytorch/pull/203068))
- Fix `torch.xpu.device_count()` ignoring `ONEAPI_DEVICE_SELECTOR` before XPU initialization, which made `init_process_group()` pick an XCCL backend that then failed to initialize ([#202844](https://github.com/pytorch/pytorch/pull/202844))
- Fix XPU synchronization events in profiler traces showing as "404: Not found" ([#207266](https://github.com/pytorch/pytorch/pull/207266))

## Accelerator

- Fix `torch.amp.GradScaler()` disabling itself on XPU and MPS; it now defaults to the current accelerator ([#196195](https://github.com/pytorch/pytorch/pull/196195))
  <!-- REVIEW: bc breaking, as for ShardedGradScaler? -->

- Fix `torch.Stream` contexts not switching the current device ([#203167](https://github.com/pytorch/pytorch/pull/203167))

- Honor the `blocking` argument of `torch.Event`, which was accepted but ignored; C++ `c10::EventFlag` values are now combinable bit flags, such as `EventFlag::TIMING | EventFlag::BLOCKING` ([#189017](https://github.com/pytorch/pytorch/pull/189017))

## JIT

- Fix wrong results from fused float32 `round` in NNC, negative-`dim` `narrow` in Static Runtime and C++ `Module::deepcopy(device)` ([#204436](https://github.com/pytorch/pytorch/pull/204436), [#200415](https://github.com/pytorch/pytorch/pull/200415), [#201847](https://github.com/pytorch/pytorch/pull/201847))

## Mobile

- Fix TorchScript `torch.device(type, index)` raising errors or ignoring the index ([#200636](https://github.com/pytorch/pytorch/pull/200636))
- Fix mobile builds wrapping overflowing storage sizes, mishandling kernel overrides, and failing in `vector_norm` with pre-2.15 selective builds ([#203242](https://github.com/pytorch/pytorch/pull/203242), [#203469](https://github.com/pytorch/pytorch/pull/203469), [#205834](https://github.com/pytorch/pytorch/pull/205834))

## Sparse Frontend

- Fix wrong results from CSR/CSC `torch.addmm` and from COO-to-CSR/BSR conversion of strided indices ([#202778](https://github.com/pytorch/pytorch/pull/202778), [#202883](https://github.com/pytorch/pytorch/pull/202883))
- Fix crashes in CUDA batched CSR `bmm`/`baddbmm`, `sspaddmm` with non-sparse inputs, and COO `mul` with zero-size dims ([#199650](https://github.com/pytorch/pytorch/pull/199650), [#199783](https://github.com/pytorch/pytorch/pull/199783), [#204266](https://github.com/pytorch/pytorch/pull/204266))

# Performance

## Python Frontend

- Parallelize CPU copies of transposed 2-D tensors, up to 50x faster ([#200770](https://github.com/pytorch/pytorch/pull/200770))

## torch.nn

- Speed up CPU `uint8` `F.interpolate` on Arm and for channels-last views like `hwc.permute(2, 0, 1)[None]` (output now channels-last) ([#205668](https://github.com/pytorch/pytorch/pull/205668), [#205662](https://github.com/pytorch/pytorch/pull/205662), [#206464](https://github.com/pytorch/pytorch/pull/206464))
  <!-- REVIEW: moved from bc breaking; only strides change. -->

- Speed up CUDA and ROCm `layer_norm`/`rms_norm` backward and the CuTeDSL `rms_norm` kernels ([#201782](https://github.com/pytorch/pytorch/pull/201782), [#197008](https://github.com/pytorch/pytorch/pull/197008), [#197009](https://github.com/pytorch/pytorch/pull/197009), [#197011](https://github.com/pytorch/pytorch/pull/197011))
  <!-- REVIEW: when do CuTeDSL kernels run? -->

- Speed up CPU `F.fold`/`F.unfold` backward, ROCm `upsample_bilinear2d` and CUDA `max_pool2d` backward ([#198123](https://github.com/pytorch/pytorch/pull/198123), [#202762](https://github.com/pytorch/pytorch/pull/202762), [#200046](https://github.com/pytorch/pytorch/pull/200046))

## Optimizer

- Speed up foreach `Rprop` by computing gradient signs per parameter group ([#206058](https://github.com/pytorch/pytorch/pull/206058))

## Autograd

- Speed up `mean` backward and cut its memory use; its gradient is now an expanded view, as with `sum` ([#202976](https://github.com/pytorch/pytorch/pull/202976))

- Reduce the overhead of autograd thread-local state ([#201876](https://github.com/pytorch/pytorch/pull/201876))
  <!-- REVIEW: also stops `torch.inference_mode` from clearing the active checkpoint `GraphExecGroup`; note it? -->

## Distributed

- Free each pipeline microbatch's loss graph after its backward to lower peak memory ([#199574](https://github.com/pytorch/pytorch/pull/199574))

## Distributed (c10d)

- Stop `get_future()` on `nccl` work from blocking the stream, restoring DDP overlap ([#204533](https://github.com/pytorch/pytorch/pull/204533))
- Place Mooncake transport host memory on its NUMA node ([#204113](https://github.com/pytorch/pytorch/pull/204113))

## Distributed Checkpointing

- Speed up `FsspecReader` loads from async filesystems such as `gs://` and `s3://` ([#194881](https://github.com/pytorch/pytorch/pull/194881))

## DTensor

- Reduce `any`/`all` on sharded DTensors locally before all-reducing, speeding up `trunc_normal_` init ([#204895](https://github.com/pytorch/pytorch/pull/204895))

## Distributed FSDP2

- Cut memory and copies on size-1 shard meshes, and speed up the mixed-dtype gradient copy-in up to 3x ([#203556](https://github.com/pytorch/pytorch/pull/203556), [#204942](https://github.com/pytorch/pytorch/pull/204942), [#204750](https://github.com/pytorch/pytorch/pull/204750), [#204752](https://github.com/pytorch/pytorch/pull/204752))

## Linear Algebra Frontend

- Speed up CUDA `torch.linalg.lu_factor` for unpivoted and rectangular batches, and fix all-NaN columns ([#193404](https://github.com/pytorch/pytorch/pull/193404), [#204630](https://github.com/pytorch/pytorch/pull/204630))
- Use oneDNN for `torch._int_mm` on AArch64 CPUs with SVE and I8MM, up to 70x faster ([#200389](https://github.com/pytorch/pytorch/pull/200389))

## Profiler

- Reduce per-op and CUDA profiling overhead ([#205175](https://github.com/pytorch/pytorch/pull/205175), [#205302](https://github.com/pytorch/pytorch/pull/205302), [#205183](https://github.com/pytorch/pytorch/pull/205183))

## FX

- Reinplace `auto_functionalized` outputs of mutable custom ops before decomposition, avoiding extra clones ([#205355](https://github.com/pytorch/pytorch/pull/205355))

## Dynamo

- Speed up tracing of Python-heavy code by 1.4x to 1.7x ([#204142](https://github.com/pytorch/pytorch/pull/204142), [#204143](https://github.com/pytorch/pytorch/pull/204143), [#204144](https://github.com/pytorch/pytorch/pull/204144), [#204145](https://github.com/pytorch/pytorch/pull/204145), [#204146](https://github.com/pytorch/pytorch/pull/204146), [#204148](https://github.com/pytorch/pytorch/pull/204148), [#204150](https://github.com/pytorch/pytorch/pull/204150), [#199935](https://github.com/pytorch/pytorch/pull/199935))
- Reduce per-call overhead of guards, stream loading and backend lookup ([#199169](https://github.com/pytorch/pytorch/pull/199169), [#198264](https://github.com/pytorch/pytorch/pull/198264), [#200299](https://github.com/pytorch/pytorch/pull/200299), [#200300](https://github.com/pytorch/pytorch/pull/200300), [#198673](https://github.com/pytorch/pytorch/pull/198673))

## Inductor

- Reduce compile time on large graphs in kernel metadata caching, index simplification, fusion, reinplacing and template precompilation ([#200953](https://github.com/pytorch/pytorch/pull/200953), [#200984](https://github.com/pytorch/pytorch/pull/200984), [#201084](https://github.com/pytorch/pytorch/pull/201084), [#201092](https://github.com/pytorch/pytorch/pull/201092), [#195515](https://github.com/pytorch/pytorch/pull/195515), [#204337](https://github.com/pytorch/pytorch/pull/204337), [#205352](https://github.com/pytorch/pytorch/pull/205352), [#203166](https://github.com/pytorch/pytorch/pull/203166))
- Fuse epilogue-only template inputs, shared-kernel template fusions, fixed-lane reduction consumers, padded-row producers and native matmul row reductions ([#200591](https://github.com/pytorch/pytorch/pull/200591), [#200211](https://github.com/pytorch/pytorch/pull/200211), [#200462](https://github.com/pytorch/pytorch/pull/200462), [#200464](https://github.com/pytorch/pytorch/pull/200464), [#200465](https://github.com/pytorch/pytorch/pull/200465), [#200466](https://github.com/pytorch/pytorch/pull/200466), [#193292](https://github.com/pytorch/pytorch/pull/193292))
- Speed up reductions and combo kernels, and add opt-in `triton.split_reductions_as_grid` and `triton.sm100_outer_reduction_r0_block_8` ([#200739](https://github.com/pytorch/pytorch/pull/200739), [#200699](https://github.com/pytorch/pytorch/pull/200699), [#200700](https://github.com/pytorch/pytorch/pull/200700), [#201073](https://github.com/pytorch/pytorch/pull/201073), [#204321](https://github.com/pytorch/pytorch/pull/204321), [#199195](https://github.com/pytorch/pytorch/pull/199195), [#184946](https://github.com/pytorch/pytorch/pull/184946), [#204114](https://github.com/pytorch/pytorch/pull/204114))
- Remove redundant `cat`/`split`, `slice`/`slice_scatter`, precision casts, dtype conversions and buffer copies, and restore the pointwise `cat` lowering ([#196943](https://github.com/pytorch/pytorch/pull/196943), [#201746](https://github.com/pytorch/pytorch/pull/201746), [#198296](https://github.com/pytorch/pytorch/pull/198296), [#196777](https://github.com/pytorch/pytorch/pull/196777), [#203888](https://github.com/pytorch/pytorch/pull/203888), [#194859](https://github.com/pytorch/pytorch/pull/194859))
- Extend partitioned scatter to `index_add`, `scatter_add`, `scatter_reduce` and `index_put`, and add `reinplace_scatter_chain_threshold` ([#194078](https://github.com/pytorch/pytorch/pull/194078), [#204118](https://github.com/pytorch/pytorch/pull/204118))
- Realize expensive producers of wide broadcasts, and hoist size-only `FloorDiv` out of kernel indexing ([#202772](https://github.com/pytorch/pytorch/pull/202772), [#205053](https://github.com/pytorch/pytorch/pull/205053))
- Speed up NVIDIA GEMMs with Blackwell templates on Jetson Thor, new configs, dynamic-shape host-side TMA and less QuACK overhead ([#202001](https://github.com/pytorch/pytorch/pull/202001), [#199864](https://github.com/pytorch/pytorch/pull/199864), [#199040](https://github.com/pytorch/pytorch/pull/199040), [#202612](https://github.com/pytorch/pytorch/pull/202612), [#194414](https://github.com/pytorch/pytorch/pull/194414), [#199846](https://github.com/pytorch/pytorch/pull/199846))
- Speed up FlexAttention on ROCm with XCC remapping (`NUM_XCCS`) and Origami configs, and prune ROCm GEMM autotuning configs ([#204453](https://github.com/pytorch/pytorch/pull/204453), [#196714](https://github.com/pytorch/pytorch/pull/196714), [#191628](https://github.com/pytorch/pytorch/pull/191628))
- Clamp out-of-range FlexAttention captured-buffer indices instead of wrapping them ([#204156](https://github.com/pytorch/pytorch/pull/204156))
- Reduce Triton launch overhead on XPU and under the profiler, and add Triton mm templates for Intel Xe2+ ([#200916](https://github.com/pytorch/pytorch/pull/200916), [#203702](https://github.com/pytorch/pytorch/pull/203702), [#200893](https://github.com/pytorch/pytorch/pull/200893))
- Add opt-in C++ backend flags (`cpp.sqrt_without_errno`, `cpp.simd_horizontal_reduction`, `cpp.force_inline_welford`, `cpp.vec_exp_u20`, `cpp.enable_cpu_flash_attention_decomposition`) ([#203519](https://github.com/pytorch/pytorch/pull/203519), [#203835](https://github.com/pytorch/pytorch/pull/203835), [#204139](https://github.com/pytorch/pytorch/pull/204139), [#204290](https://github.com/pytorch/pytorch/pull/204290), [#203978](https://github.com/pytorch/pytorch/pull/203978))
- Fuse the `mul(scale)` masked SDPA pattern, and speed up `max_pool2d_with_indices_backward` ([#202595](https://github.com/pytorch/pytorch/pull/202595), [#195124](https://github.com/pytorch/pytorch/pull/195124))
- Use reciprocal multiplies in CuTeDSL code, and pool unbacked-size buffers in memory planning ([#201085](https://github.com/pytorch/pytorch/pull/201085), [#206323](https://github.com/pytorch/pytorch/pull/206323))
- Speed up compiled `torch.topk` on CUDA for `k` up to 16 over last-dim rows of up to 1024 elements by decomposing it into fused argmax rounds; with ties, index order can differ from eager ([#200740](https://github.com/pytorch/pytorch/pull/200740))

## Ahead-Of-Time Inductor (AOTI)

- Speed up AOTInductor model loading on ROCm with pinned staging buffers ([#204193](https://github.com/pytorch/pytorch/pull/204193))

- Cut AOTInductor and C++ wrapper peak memory and kernel time: free unused fallback outputs early, prefer shared memory for large Triton kernels, build GEMM TMA descriptors on the host ([#202963](https://github.com/pytorch/pytorch/pull/202963), [#201488](https://github.com/pytorch/pytorch/pull/201488), [#202712](https://github.com/pytorch/pytorch/pull/202712))
  <!-- REVIEW: #202712 cites only TLX templates; confirm OSS templates benefit -->

## Export

- Speed up `torch.export.export` with many `no_grad` or `autocast` blocks, and `torch.export.load` with many symbolic shapes ([#204723](https://github.com/pytorch/pytorch/pull/204723), [#200337](https://github.com/pytorch/pytorch/pull/200337))

## AOTDispatcher

- Reduce per-call overhead of compiled functions whose inputs require grad ([#199186](https://github.com/pytorch/pytorch/pull/199186), [#199187](https://github.com/pytorch/pytorch/pull/199187), [#199408](https://github.com/pytorch/pytorch/pull/199408))

## Composability

- Speed up `FakeTensorMode` for custom ops and for dispatch cache hits under dynamic shapes ([#202552](https://github.com/pytorch/pytorch/pull/202552), [#192047](https://github.com/pytorch/pytorch/pull/192047))

## Quantization

- Speed up CPU quantized `embedding_bag` by caching FBGEMM kernels ([#199610](https://github.com/pytorch/pytorch/pull/199610), [#200898](https://github.com/pytorch/pytorch/pull/200898))
- Avoid full-size temporaries in observers, embedding losses and `torch.distributions` ([#203989](https://github.com/pytorch/pytorch/pull/203989))

## Foreach

- Fuse CUDA `_foreach_add` and `_foreach_sub` for `float32` lists mixed with `float16` or `bfloat16` lists ([#203910](https://github.com/pytorch/pytorch/pull/203910), [#205360](https://github.com/pytorch/pytorch/pull/205360))

## C++ Frontend

- Skip the dispatcher in stable `zero_`, `copy_`, `clone`, `new_empty` and `new_zeros` ([#202918](https://github.com/pytorch/pytorch/pull/202918))

## Release Engineering

- Build macOS wheels with oneDNN on Accelerate instead of NNPACK: CPU convolutions are about 2.6x and LSTMs up to 2x faster on Apple silicon ([#203227](https://github.com/pytorch/pytorch/pull/203227), [#204481](https://github.com/pytorch/pytorch/pull/204481))
  <!-- REVIEW: #204481 also drops the Metal export and Core ML delegate from macOS wheels; confirm not BC. -->

## CUDA

- Speed up CUDA permute copies and strided copies with a contiguous inner dimension ([#199710](https://github.com/pytorch/pytorch/pull/199710), [#199986](https://github.com/pytorch/pytorch/pull/199986))

- Speed up `index_copy` and `scatter`, plus `gather`, scans and `layer_norm`/`rms_norm` on short rows ([#201814](https://github.com/pytorch/pytorch/pull/201814), [#203249](https://github.com/pytorch/pytorch/pull/203249), [#199598](https://github.com/pytorch/pytorch/pull/199598), [#200593](https://github.com/pytorch/pytorch/pull/200593))

- Speed up the `torch._assert_async` kernel used by compiled graphs ([#204293](https://github.com/pytorch/pytorch/pull/204293))

- Ship precompiled Triton kernels for outer-product `bmm` on Hopper and Blackwell ([#196508](https://github.com/pytorch/pytorch/pull/196508))
  <!-- REVIEW: Confirm they ship in CUDA wheels. -->

- Reduce `scatter_add` CPU overhead when CuTeDSL is installed ([#202114](https://github.com/pytorch/pytorch/pull/202114))

- Avoid stalling other GPUs' pinned-memory work while emptying the pinned cache ([#200733](https://github.com/pytorch/pytorch/pull/200733))

## cuDNN

- Reduce cuDNN SDPA backward memory for nested and variable-length inputs such as `varlen_attn` ([#200847](https://github.com/pytorch/pytorch/pull/200847))

## CPU (AArch64)

- Speed up vectorized `float64` kernels on AArch64 with SVE FMA and NEON `int64` conversions ([#200724](https://github.com/pytorch/pytorch/pull/200724), [#200730](https://github.com/pytorch/pytorch/pull/200730))

## MPS

- Move more MPS ops to native Metal kernels, including SDPA, normalization, `LSTM` and FFTs ([#201745](https://github.com/pytorch/pytorch/pull/201745), [#201765](https://github.com/pytorch/pytorch/pull/201765), [#201411](https://github.com/pytorch/pytorch/pull/201411), [#203392](https://github.com/pytorch/pytorch/pull/203392), [#203984](https://github.com/pytorch/pytorch/pull/203984), [#201361](https://github.com/pytorch/pytorch/pull/201361), [#203032](https://github.com/pytorch/pytorch/pull/203032), [#203033](https://github.com/pytorch/pytorch/pull/203033), [#203457](https://github.com/pytorch/pytorch/pull/203457), [#203458](https://github.com/pytorch/pytorch/pull/203458), [#203459](https://github.com/pytorch/pytorch/pull/203459), [#205399](https://github.com/pytorch/pytorch/pull/205399), [#202745](https://github.com/pytorch/pytorch/pull/202745), [#202746](https://github.com/pytorch/pytorch/pull/202746), [#202943](https://github.com/pytorch/pytorch/pull/202943), [#206683](https://github.com/pytorch/pytorch/pull/206683), [#201724](https://github.com/pytorch/pytorch/pull/201724), [#202121](https://github.com/pytorch/pytorch/pull/202121), [#203015](https://github.com/pytorch/pytorch/pull/203015), [#202930](https://github.com/pytorch/pytorch/pull/202930), [#202742](https://github.com/pytorch/pytorch/pull/202742), [#202662](https://github.com/pytorch/pytorch/pull/202662), [#202663](https://github.com/pytorch/pytorch/pull/202663), [#201310](https://github.com/pytorch/pytorch/pull/201310), [#201998](https://github.com/pytorch/pytorch/pull/201998), [#201999](https://github.com/pytorch/pytorch/pull/201999), [#202000](https://github.com/pytorch/pytorch/pull/202000), [#200791](https://github.com/pytorch/pytorch/pull/200791), [#202301](https://github.com/pytorch/pytorch/pull/202301), [#201351](https://github.com/pytorch/pytorch/pull/201351), [#202302](https://github.com/pytorch/pytorch/pull/202302), [#202541](https://github.com/pytorch/pytorch/pull/202541), [#202311](https://github.com/pytorch/pytorch/pull/202311), [#202542](https://github.com/pytorch/pytorch/pull/202542), [#202312](https://github.com/pytorch/pytorch/pull/202312), [#202630](https://github.com/pytorch/pytorch/pull/202630))
- Speed up MPS SDPA, elementwise, reduction, `bincount` and linalg kernels, and fix slowdowns in upsampling, `Adam` and `softmax` ([#206767](https://github.com/pytorch/pytorch/pull/206767), [#207064](https://github.com/pytorch/pytorch/pull/207064), [#201997](https://github.com/pytorch/pytorch/pull/201997), [#202036](https://github.com/pytorch/pytorch/pull/202036), [#202300](https://github.com/pytorch/pytorch/pull/202300), [#202373](https://github.com/pytorch/pytorch/pull/202373), [#202744](https://github.com/pytorch/pytorch/pull/202744), [#206654](https://github.com/pytorch/pytorch/pull/206654), [#206975](https://github.com/pytorch/pytorch/pull/206975), [#206979](https://github.com/pytorch/pytorch/pull/206979), [#201045](https://github.com/pytorch/pytorch/pull/201045), [#206893](https://github.com/pytorch/pytorch/pull/206893), [#203272](https://github.com/pytorch/pytorch/pull/203272), [#199689](https://github.com/pytorch/pytorch/pull/199689), [#200181](https://github.com/pytorch/pytorch/pull/200181), [#202545](https://github.com/pytorch/pytorch/pull/202545), [#205038](https://github.com/pytorch/pytorch/pull/205038), [#205477](https://github.com/pytorch/pytorch/pull/205477), [#206239](https://github.com/pytorch/pytorch/pull/206239), [#206243](https://github.com/pytorch/pytorch/pull/206243))

## ROCm

- Speed up `torch.topk`, `kthvalue`, `median` and `nanmedian`, and extend the gfx950 FlyDSL `topk` kernels ([#199848](https://github.com/pytorch/pytorch/pull/199848), [#200328](https://github.com/pytorch/pytorch/pull/200328), [#204288](https://github.com/pytorch/pytorch/pull/204288), [#204687](https://github.com/pytorch/pytorch/pull/204687), [#205550](https://github.com/pytorch/pytorch/pull/205550), [#206351](https://github.com/pytorch/pytorch/pull/206351))

- Speed up `cumsum`/`cumprod` on gfx950 and gfx1250, `index_add_` with duplicate indices, and `torch.stft` ([#206268](https://github.com/pytorch/pytorch/pull/206268), [#200477](https://github.com/pytorch/pytorch/pull/200477), [#199834](https://github.com/pytorch/pytorch/pull/199834))

- Speed up elementwise kernels on tensor tails ([#202197](https://github.com/pytorch/pytorch/pull/202197), [#202201](https://github.com/pytorch/pytorch/pull/202201))

- Reduce CK flash-attention backward memory at long sequences ([#204651](https://github.com/pytorch/pytorch/pull/204651))

- On ROCm, `torch.nn.functional.grouped_mm` now picks CK-Tile or the default hipBLASLt backend per call with a shape heuristic when `ROCM_ALLOW_GROUP_GEMM_CK_TILE` is unset (about 11% faster for fp16/bf16 on MI355X); `1` always uses CK-Tile and `0` never does, so set `ROCM_ALLOW_GROUP_GEMM_CK_TILE=0` to restore the 2.15 default. CK-Tile is now tried before the older CK backend, so `ROCM_ALLOW_GROUP_GEMM_CK=1` users who want CK for every shape must also set `ROCM_ALLOW_GROUP_GEMM_CK_TILE=0`; env var semantics are from the merged diff, not run on ROCm ([#204242](https://github.com/pytorch/pytorch/pull/204242))
  <!-- REVIEW: ROCm-only grouped GEMM backend selection; was drafted as bc breaking in linalg_frontend with a REVIEW asking bc breaking vs performance, and performance fits since the 2.15 default stays one env var away -->

## XPU

- Speed up FFT, LayerNorm, BatchNorm, reductions, foreach ops and RNG ([#200708](https://github.com/pytorch/pytorch/pull/200708), [#204228](https://github.com/pytorch/pytorch/pull/204228), [#205300](https://github.com/pytorch/pytorch/pull/205300), [#206469](https://github.com/pytorch/pytorch/pull/206469))
- Reduce Inductor static launcher overhead (`TORCHINDUCTOR_XPU_EVENTLESS_SUBMIT=0` opts out) ([#200891](https://github.com/pytorch/pytorch/pull/200891), [#204059](https://github.com/pytorch/pytorch/pull/204059))

## Complex Frontend

- Speed up assigning a scalar to `.real` or `.imag` ([#188973](https://github.com/pytorch/pytorch/pull/188973))

## JIT

- Speed up TorchScript alias analysis and C++ (un)pickling ([#196842](https://github.com/pytorch/pytorch/pull/196842), [#202247](https://github.com/pytorch/pytorch/pull/202247), [#202672](https://github.com/pytorch/pytorch/pull/202672))

## Sparse Frontend

- Speed up CSR sparse-dense matmul on CPU ([#188237](https://github.com/pytorch/pytorch/pull/188237))

# Documentation

## Python Frontend

- Document the experimental stateless RNG `torch.func._random` and link it from `torch.manual_seed` ([#205522](https://github.com/pytorch/pytorch/pull/205522), [#196020](https://github.com/pytorch/pytorch/pull/196020))
- Nest the `torch.utils` submodule pages under `torch.utils` in the docs ([#201404](https://github.com/pytorch/pytorch/pull/201404))
- Document `torch.clamp_min` and `torch.clamp_max` ([#206846](https://github.com/pytorch/pytorch/pull/206846))

## torch.nn

- Document adaptive max pooling regions, `SDPBackend`, and parameter types of several pooling and loss functions ([#196346](https://github.com/pytorch/pytorch/pull/196346), [#201175](https://github.com/pytorch/pytorch/pull/201175), [#199695](https://github.com/pytorch/pytorch/pull/199695), [#205720](https://github.com/pytorch/pytorch/pull/205720), [#206165](https://github.com/pytorch/pytorch/pull/206165))
- Fix the `grouped_mm` docs and cross-reference the sigmoid APIs ([#191653](https://github.com/pytorch/pytorch/pull/191653), [#206287](https://github.com/pytorch/pytorch/pull/206287))

## Distributed

- Document that the deprecated `torch.distributed.nn.functional` backward is wrong for non-`SUM` reductions ([#200971](https://github.com/pytorch/pytorch/pull/200971))
- Document all c10d backends, `TORCH_NCCL_*` variables, the window API and missing APIs; reorganize the distributed docs ([#200869](https://github.com/pytorch/pytorch/pull/200869), [#200870](https://github.com/pytorch/pytorch/pull/200870), [#201405](https://github.com/pytorch/pytorch/pull/201405), [#201077](https://github.com/pytorch/pytorch/pull/201077), [#201160](https://github.com/pytorch/pytorch/pull/201160), [#201182](https://github.com/pytorch/pytorch/pull/201182), [#202108](https://github.com/pytorch/pytorch/pull/202108))
- Document symmetric memory op maturity and `record_stream` limits, and the token-switch backend contract ([#200336](https://github.com/pytorch/pytorch/pull/200336), [#203745](https://github.com/pytorch/pytorch/pull/203745), [#198963](https://github.com/pytorch/pytorch/pull/198963))
- Move the `torch.distributed` submodule pages (`distributed.tensor`, FSDP, RPC, elastic and others) under `distributed/` in the docs; the old URLs redirect but drop their `#anchors` ([#200857](https://github.com/pytorch/pytorch/pull/200857))

## Distributed (c10d)

- Document process group hooks and the built-in hooks ([#201436](https://github.com/pytorch/pytorch/pull/201436))
- Add examples to the `reduce_scatter` docstring and fix misleading comments in distributed docstring examples ([#190935](https://github.com/pytorch/pytorch/pull/190935))

## Distributed Checkpointing

- Fix the DCP Hugging Face storage docs and mark `save_state_dict`/`load_state_dict` deprecated ([#200873](https://github.com/pytorch/pytorch/pull/200873))

## Distributed FSDP

- Note deprecated FSDP1 APIs in their docs, document `StateDictType`, `ShardedGradScaler`, wrap policies and `ParallelStyle`, and fix stale pipelining and DTensor docs ([#200871](https://github.com/pytorch/pytorch/pull/200871))

## TorchElastic

- Fix torchrun and elastic docs and rewrite the customization guide ([#200872](https://github.com/pytorch/pytorch/pull/200872))

## Linear Algebra Frontend

- Fix section headers in the `torch.svd_lowrank` and `torch.pca_lowrank` docs ([#204538](https://github.com/pytorch/pytorch/pull/204538))

## Dynamo

- Document fine-grained tracing APIs and precompile serving misses, and remove an obsolete variable from the FAQ ([#198297](https://github.com/pytorch/pytorch/pull/198297), [#206178](https://github.com/pytorch/pytorch/pull/206178), [#201022](https://github.com/pytorch/pytorch/pull/201022))

## Inductor

- Clarify when to use `torch.library.wrap_triton` with `triton_op` ([#204238](https://github.com/pytorch/pytorch/pull/204238))

## Export

- Document keeping a `torch.autocast` entered outside the exported module ([#205170](https://github.com/pytorch/pytorch/pull/205170))

## C++ Frontend

- Document `torch::stable::Generator` and the stable ABI's per-call host overhead ([#206512](https://github.com/pytorch/pytorch/pull/206512), [#202438](https://github.com/pytorch/pytorch/pull/202438))

## Release Engineering

- Remove the pre-review step from the PR lifecycle in `CONTRIBUTING.md` ([#204234](https://github.com/pytorch/pytorch/pull/204234))

## CUDA

- Document NVLink-C2C CUDA-to-CPU transfers and NVML locality limits; fix `get_rotating_buffer_size()` units ([#199737](https://github.com/pytorch/pytorch/pull/199737), [#199130](https://github.com/pytorch/pytorch/pull/199130), [#197422](https://github.com/pytorch/pytorch/pull/197422))

## MPS

- Document the `torch.mps` stream APIs ([#203652](https://github.com/pytorch/pytorch/pull/203652))

## XPU

- List Nova Lake S as validated hardware in the Intel GPU guide ([#206773](https://github.com/pytorch/pytorch/pull/206773))
- Make installing the Intel GPU driver and then `pip install` the primary path in the Intel GPU Getting Started guide ([#206706](https://github.com/pytorch/pytorch/pull/206706))

## Accelerator

- Add a guide on reusing PyTorch tests for out-of-tree accelerator backends ([#189376](https://github.com/pytorch/pytorch/pull/189376))
- Move the `torch.mtia.memory` and `torch.mtia.mtia_graph` doc pages under `torch.mtia` in the docs sidebar ([#201403](https://github.com/pytorch/pytorch/pull/201403))

## Functorch

- Document the prototype stateless RNG module `torch.func._random` ([#205151](https://github.com/pytorch/pytorch/pull/205151))

# Security

## Python Frontend

- Fix an integer overflow that let a crafted file bypass the storage file reader's size check ([#202236](https://github.com/pytorch/pytorch/pull/202236))
- Block the `traceback` and `linecache` modules in the `weights_only` unpickler, closing an arbitrary file read through `torch.load(weights_only=True)`; allowlist entries from blocklisted modules are now ignored ([#200797](https://github.com/pytorch/pytorch/pull/200797))

## Inductor

- Parse compiler bisector state files with `ast.literal_eval` instead of `eval`, so a state file can no longer execute code ([#205235](https://github.com/pytorch/pytorch/pull/205235))
  <!-- REVIEW: Hardening with no known exploit; security or improvements? -->

## Mobile

- Bounds-check operator indices when loading lite interpreter models ([#202626](https://github.com/pytorch/pytorch/pull/202626))

# Developers

## Distributed

- Update bundled NCCL EP to v0.2; disable `USE_NCCL_EP` without an sm_90+ target ([#204741](https://github.com/pytorch/pytorch/pull/204741))

## Distributed (c10d)

- Build NCCL EP for token-switch dispatch from `nccl-extensions` instead of nccl4py ([#199948](https://github.com/pytorch/pytorch/pull/199948), [#202459](https://github.com/pytorch/pytorch/pull/202459))

- Reimplement the `fake` backend in Python; collectives return `Work`, not `FakeWork` ([#202141](https://github.com/pytorch/pytorch/pull/202141))
  <!-- REVIEW: moved from bc breaking; test-only backend -->

## Distributed FSDP2

- Fix building the chunk-cat CUDA kernel with ROCm 6.2.1's clang ([#202130](https://github.com/pytorch/pytorch/pull/202130))

## Profiler

- Remove the no-op `adjust_profiler_step` argument of `_ExperimentalConfig` (now a `TypeError`); older pickles no longer load ([#202132](https://github.com/pytorch/pytorch/pull/202132))
- Deprecate `_ExtraFields_TorchOp.allow_tf32_cublas` (removal in 2.18); use `torch.backends.cuda.matmul.fp32_precision` instead ([#205209](https://github.com/pytorch/pytorch/pull/205209))

## Inductor

- Let out-of-tree backends use the static Triton launcher, GPU autotuning benchmarks and custom driver setup ([#196952](https://github.com/pytorch/pytorch/pull/196952), [#199806](https://github.com/pytorch/pytorch/pull/199806), [#200982](https://github.com/pytorch/pytorch/pull/200982))
- Document post-grad FX pass invariants ([#200690](https://github.com/pytorch/pytorch/pull/200690))
- Add the `InductorChoices.multi_template_fusion_decision` hook ([#202668](https://github.com/pytorch/pytorch/pull/202668))
- Fix `TemplateBuffer.build_multi_outputs` for external template backends such as Helion ([#205348](https://github.com/pytorch/pytorch/pull/205348))
- Rename Inductor's Z tiling axis to `z0_` and `ZBLOCK` to `Z0_BLOCK`; out-of-tree backends must update `size_hints["z"]`, `znumel` and `ZBLOCK` references ([#204273](https://github.com/pytorch/pytorch/pull/204273))

## Ahead-Of-Time Inductor (AOTI)

- Let out-of-tree backends reuse AOTInductor and `cpp_wrapper` codegen: generic PrivateUse1 headers, `DeviceOpOverrides.get_aten_c_shim_ops()`, and a device-agnostic MPS wrapper ([#205501](https://github.com/pytorch/pytorch/pull/205501), [#204397](https://github.com/pytorch/pytorch/pull/204397), [#196250](https://github.com/pytorch/pytorch/pull/196250))

## Composability

- `FakeTensorConverter.from_meta_and_device` now raises `AssertionError` for a tensor that is already fake ([#202699](https://github.com/pytorch/pytorch/pull/202699))

## Quantization

- Mark QNNPACK AArch64 assembly kernels BTI-compatible ([#202805](https://github.com/pytorch/pytorch/pull/202805))

## C++ Frontend

- Give `torch::headeronly` APIs hidden visibility so extensions built against another libtorch version still load ([#200126](https://github.com/pytorch/pytorch/pull/200126))

## Build Frontend

- Build NCCL EP by default with CUDA and NCCL; set `USE_NCCL_EP=OFF` to opt out ([#204363](https://github.com/pytorch/pytorch/pull/204363))
  <!-- REVIEW: does the NCCL EP feature need a distributed entry? -->

- Fail CMake configuration on Python 3.10 with `Python < 3.11 is no longer supported by PyTorch` ([#202290](https://github.com/pytorch/pytorch/pull/202290))
  <!-- REVIEW: group with #202271 (skip worksheet)? -->

- Fix `import torch` in editable installs whose checkout holds stale build artifacts ([#195587](https://github.com/pytorch/pytorch/pull/195587))

- Add the `LLVM_BOLT_PROFILES_DIR` option and profile match reporting for BOLT builds ([#199607](https://github.com/pytorch/pytorch/pull/199607), [#199854](https://github.com/pytorch/pytorch/pull/199854))

- Support offline NNPACK builds via `PYTHON_SIX_SOURCE_DIR` ([#188263](https://github.com/pytorch/pytorch/pull/188263))

- Remove the CMake mobile build path (`INTERN_BUILD_MOBILE`) ([#205514](https://github.com/pytorch/pytorch/pull/205514))

## Release Engineering

- Require scikit-build-core 1.1.1; editable installs keep build artifacts in `build/install/<wheel tag>/` instead of re-zipping a wheel ([#200913](https://github.com/pytorch/pytorch/pull/200913))
- Let environment variables override `-D`, `pyproject.toml` and the CMake cache for every build option, including `BLAS` and `TORCH_CUDA_ARCH_LIST` ([#201666](https://github.com/pytorch/pytorch/pull/201666))
- Build oneDNN by default (`USE_MKLDNN=ON`) on all AArch64 CPUs, including Apple silicon ([#203582](https://github.com/pytorch/pytorch/pull/203582))
- Remove the `TH_BINARY_BUILD` environment variable from wheel builds ([#204482](https://github.com/pytorch/pytorch/pull/204482))
- Make downstream Linux wheel builds customizable via `repair_wheel.py` hooks and explicit `USE_MKLDNN`/`BLAS` settings, and keep their Triton dependency ([#201033](https://github.com/pytorch/pytorch/pull/201033), [#201021](https://github.com/pytorch/pytorch/pull/201021), [#201025](https://github.com/pytorch/pytorch/pull/201025))
- Move the Kineto sources from `third_party/kineto` into `torch/csrc/profiler/kineto` ([#201220](https://github.com/pytorch/pytorch/pull/201220))
- Support GitHub-native PR stacks in `@pytorchbot merge`, `revert` and `rebase`, and keep PR stacks under 10 PRs ([#199713](https://github.com/pytorch/pytorch/pull/199713), [#199714](https://github.com/pytorch/pytorch/pull/199714), [#199715](https://github.com/pytorch/pytorch/pull/199715), [#199716](https://github.com/pytorch/pytorch/pull/199716), [#199717](https://github.com/pytorch/pytorch/pull/199717), [#202800](https://github.com/pytorch/pytorch/pull/202800))

## CUDA

- Invalidate cached CuTeDSL kernels when `torch/_native/ops` sources change ([#200057](https://github.com/pytorch/pytorch/pull/200057))

## CPU (x86)

- Fix AVX2 `Vectorized<Half/BFloat16>::zero_mask()` ([#202480](https://github.com/pytorch/pytorch/pull/202480))

## CPU (AArch64)

- Add `VecBool<T>`: on SVE, `Vectorized` comparisons now return an `svbool_t` predicate instead of a mask ([#202420](https://github.com/pytorch/pytorch/pull/202420))
  <!-- REVIEW: Do out-of-tree SVE kernels need a migration note? -->

## ROCm

- Add the `TORCH_CK_GEMM_ARCH_LIST` and `USE_ROCM_CK_SDPA_GFX11` build options ([#201113](https://github.com/pytorch/pytorch/pull/201113), [#203095](https://github.com/pytorch/pytorch/pull/203095))
- Keep a HIP compiler set before `find_package(Torch)` ([#201449](https://github.com/pytorch/pytorch/pull/201449))
- Fix ROCm source builds on Windows, ppc64le, TheRock and mixed `PYTORCH_ROCM_ARCH` lists ([#191629](https://github.com/pytorch/pytorch/pull/191629), [#200931](https://github.com/pytorch/pytorch/pull/200931), [#201482](https://github.com/pytorch/pytorch/pull/201482), [#203671](https://github.com/pytorch/pytorch/pull/203671), [#204064](https://github.com/pytorch/pytorch/pull/204064), [#200054](https://github.com/pytorch/pytorch/pull/200054), [#205584](https://github.com/pytorch/pytorch/pull/205584))

## XPU

- Add `c10::xpu::register_host_memory`, `unregister_host_memory` and `memcpy_and_sync` ([#195819](https://github.com/pytorch/pytorch/pull/195819), [#206217](https://github.com/pytorch/pytorch/pull/206217))

- Require oneAPI DPC++/C++ 2026.1+ to build; silence IPC deprecation warnings with 2026.2 ([#206254](https://github.com/pytorch/pytorch/pull/206254), [#202208](https://github.com/pytorch/pytorch/pull/202208))
  <!-- REVIEW: 2026.1.0 or 2026.1.1 (XPUGraph needed 2026.1.1)? -->

- Remove the unused `torch::sycl` CMake target; use `torch::xpurt` ([#195312](https://github.com/pytorch/pytorch/pull/195312))

## Accelerator

- Let out-of-tree backends implement IPC events in `c10::Event`, configure `@modules` tests, and skip tests with `PYTORCH_TEST_EXCLUDE_HW_CLASSIFICATION` ([#193111](https://github.com/pytorch/pytorch/pull/193111), [#189387](https://github.com/pytorch/pytorch/pull/189387), [#203694](https://github.com/pytorch/pytorch/pull/203694))

## JIT

- Support building NNC against LLVM 24, keeping FMA fusion ([#201870](https://github.com/pytorch/pytorch/pull/201870), [#203859](https://github.com/pytorch/pytorch/pull/203859), [#201871](https://github.com/pytorch/pytorch/pull/201871))

## Mobile

- Remove unused and mobile-only CMake options, e.g. `BUILD_LITE_INTERPRETER` and `USE_VULKAN` ([#205513](https://github.com/pytorch/pytorch/pull/205513), [#205515](https://github.com/pytorch/pytorch/pull/205515))
