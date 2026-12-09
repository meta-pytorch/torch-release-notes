
# Release notes worksheet: distributed (c10d)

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

## distributed (c10d)
### bc breaking
- Remove the legacy NCCL backend: `nccl-legacy` is gone and `TORCH_DIST_USE_NCCL2=0` has no effect ([#205374](https://github.com/pytorch/pytorch/pull/205374))

  The 2.15 notes announced this removal. `nccl` and `nccl-lazy` always use the new implementation, and `init_process_group("nccl-legacy")` fails with `AssertionError: Unknown backend type nccl-legacy`. `dist.ProcessGroupNCCL` is now the new class, so legacy-only methods such as `comm_split_count()` are gone and the `ProcessGroupNCCL(store, rank, size, timeout=...)` constructor is removed; set `Options._timeout` instead. C++ extensions must include `c10d/nccl2/ProcessGroupNCCL.hpp`.

  Version 2.15:
  ```python
  dist.init_process_group("nccl-legacy")
  ```

  Version 2.16:
  ```python
  dist.init_process_group("nccl", device_id=torch.device("cuda", local_rank))
  ```
- Remove the legacy `TCPStore` backend; `use_libuv=False` is ignored and deprecated ([#204261](https://github.com/pytorch/pytorch/pull/204261))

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
- Remove `torch.distributed.config.use_torchcomms` and `TORCH_DISTRIBUTED_USE_TORCHCOMMS` ([#205741](https://github.com/pytorch/pytorch/pull/205741))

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
- Remove process group completion hooks ([#203328](https://github.com/pytorch/pytorch/pull/203328))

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
- Replace `new_transport_rank` in the experimental `torch.distributed._transport` API with `Transport.connect_rank` ([#202670](https://github.com/pytorch/pytorch/pull/202670))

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
### deprecation
- Deprecate `torch.distributed.nn.functional` in favor of `torch.distributed.functional_collectives` ([#200480](https://github.com/pytorch/pytorch/pull/200480), [#200971](https://github.com/pytorch/pytorch/pull/200971))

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
### new features
- Add per-collective NCCL configuration: `nccl` and `nccl-lazy` collectives take a `config` argument (NCCL 2.31+, e.g. with nccl4py 0.5.0+, or RCCL 2.31+ on ROCm), also under functional collectives and `torch.compile` ([#194826](https://github.com/pytorch/pytorch/pull/194826), [#199224](https://github.com/pytorch/pytorch/pull/199224), [#202250](https://github.com/pytorch/pytorch/pull/202250))
- Add the public `torch.distributed.functional_collectives` module ([#200479](https://github.com/pytorch/pytorch/pull/200479))
- Add opt-in TLS to `TCPStore`, with certificates or TLS 1.3 pre-shared keys, and NCCL TCP socket encryption (NCCL 2.32.3+) via `ProcessGroupNCCL.Options.encryption_psk` ([#204159](https://github.com/pytorch/pytorch/pull/204159), [#204294](https://github.com/pytorch/pytorch/pull/204294), [#204291](https://github.com/pytorch/pytorch/pull/204291))
- Add a Mooncake backend, peer notifications, buffer slicing and multi-peer endpoints to the experimental `torch.distributed._transport` API ([#202780](https://github.com/pytorch/pytorch/pull/202780), [#202536](https://github.com/pytorch/pytorch/pull/202536), [#204136](https://github.com/pytorch/pytorch/pull/204136), [#204249](https://github.com/pytorch/pytorch/pull/204249), [#202535](https://github.com/pytorch/pytorch/pull/202535), [#203461](https://github.com/pytorch/pytorch/pull/203461))
- Support `NCCLSymmetricMemory` on ROCm (RCCL 2.30.4+) ([#192524](https://github.com/pytorch/pytorch/pull/192524))
### improvements
- Add functional `reduce`, `gather`, and `scatter` (with autograd) in `torch.distributed._functional_collectives`, autograd for functional `broadcast`, and backward for `avg` `reduce_scatter` and `product` `all_reduce` ([#200881](https://github.com/pytorch/pytorch/pull/200881), [#200882](https://github.com/pytorch/pytorch/pull/200882), [#200880](https://github.com/pytorch/pytorch/pull/200880))
- Reuse NVSHMEM teams, take `group_name` in NCCL symmetric memory ops, and add Triton `reduce` on ROCm ([#196349](https://github.com/pytorch/pytorch/pull/196349), [#199972](https://github.com/pytorch/pytorch/pull/199972), [#200202](https://github.com/pytorch/pytorch/pull/200202))
- Enable async tensor parallelism and UALink fabric-handle IPC on ROCm ([#177961](https://github.com/pytorch/pytorch/pull/177961), [#204073](https://github.com/pytorch/pytorch/pull/204073), [#202830](https://github.com/pytorch/pytorch/pull/202830))
- Add `ProcessGroupNCCL.NCCLConfig.nvls_host_mode`, `register_mem_pool` on `nccl-lazy`, and NCCL kernel metadata in CUDA graph traces ([#200335](https://github.com/pytorch/pytorch/pull/200335), [#201432](https://github.com/pytorch/pytorch/pull/201432), [#199221](https://github.com/pytorch/pytorch/pull/199221))
- Let Python `Work` subclasses override more methods and implement `get_future_result()` for Gloo and `fake`, and keep `Backend.Options` subclasses across `split_group` ([#200849](https://github.com/pytorch/pytorch/pull/200849), [#203541](https://github.com/pytorch/pytorch/pull/203541), [#203542](https://github.com/pytorch/pytorch/pull/203542), [#203540](https://github.com/pytorch/pytorch/pull/203540), [#202176](https://github.com/pytorch/pytorch/pull/202176))
- Fire process group hooks for `split_group`, `new_window` and `reconfigure`, and record Gloo in Flight Recorder ([#203543](https://github.com/pytorch/pytorch/pull/203543), [#203544](https://github.com/pytorch/pytorch/pull/203544), [#194421](https://github.com/pytorch/pytorch/pull/194421))
- Build the libuv `TCPStore` backend on Windows, where it is now the default ([#204260](https://github.com/pytorch/pytorch/pull/204260))
- Support `topk_weights` gradients in the experimental token-switch MoE dispatch ([#201642](https://github.com/pytorch/pytorch/pull/201642))
### bug fixes
- Fix hangs and races in the `nccl` backend around timeouts, `shutdown()`, `shrink_group`, `barrier()`, `reconfigure()` and CUDA graphs ([#197467](https://github.com/pytorch/pytorch/pull/197467), [#199429](https://github.com/pytorch/pytorch/pull/199429), [#199237](https://github.com/pytorch/pytorch/pull/199237), [#200673](https://github.com/pytorch/pytorch/pull/200673), [#194775](https://github.com/pytorch/pytorch/pull/194775), [#202783](https://github.com/pytorch/pytorch/pull/202783), [#205578](https://github.com/pytorch/pytorch/pull/205578), [#198873](https://github.com/pytorch/pytorch/pull/198873), [#199439](https://github.com/pytorch/pytorch/pull/199439), [#206476](https://github.com/pytorch/pytorch/pull/206476))
- Fix `split_group` crashes and errors with `device_id` groups and Python `Backend` subclasses ([#200680](https://github.com/pytorch/pytorch/pull/200680), [#202072](https://github.com/pytorch/pytorch/pull/202072), [#202194](https://github.com/pytorch/pytorch/pull/202194), [#200252](https://github.com/pytorch/pytorch/pull/200252), [#199924](https://github.com/pytorch/pytorch/pull/199924), [#200207](https://github.com/pytorch/pytorch/pull/200207))
- Fix memory leaks, deadlocks and wrong results in symmetric memory, including on ROCm ([#200021](https://github.com/pytorch/pytorch/pull/200021), [#200738](https://github.com/pytorch/pytorch/pull/200738), [#201842](https://github.com/pytorch/pytorch/pull/201842), [#201284](https://github.com/pytorch/pytorch/pull/201284), [#199618](https://github.com/pytorch/pytorch/pull/199618), [#201259](https://github.com/pytorch/pytorch/pull/201259), [#199418](https://github.com/pytorch/pytorch/pull/199418), [#201446](https://github.com/pytorch/pytorch/pull/201446), [#205273](https://github.com/pytorch/pytorch/pull/205273), [#202590](https://github.com/pytorch/pytorch/pull/202590), [#205968](https://github.com/pytorch/pytorch/pull/205968))
- Raise clear symmetric memory errors during CUDA graph capture, for a long `TMPDIR`, or with NCCL older than 2.28 ([#197857](https://github.com/pytorch/pytorch/pull/197857), [#204252](https://github.com/pytorch/pytorch/pull/204252), [#185227](https://github.com/pytorch/pytorch/pull/185227))
- Fix a `TCPStore` warning, `PrefixStore` barrier timeouts, and garbled log addresses ([#205863](https://github.com/pytorch/pytorch/pull/205863), [#201558](https://github.com/pytorch/pytorch/pull/201558), [#205933](https://github.com/pytorch/pytorch/pull/205933))
- Fix `gather_single`, FP8 `broadcast` and `comm_name` in the `nccl` backend ([#205316](https://github.com/pytorch/pytorch/pull/205316), [#189348](https://github.com/pytorch/pytorch/pull/189348), [#199590](https://github.com/pytorch/pytorch/pull/199590))
- Fix a Gloo deadlock under `torch.compile` ([#206050](https://github.com/pytorch/pytorch/pull/206050))
- Fix `FakeProcessGroup` collectives breaking backward ([#201606](https://github.com/pytorch/pytorch/pull/201606))
- Fix NIXL transport hangs; always enable the progress thread and remove the broken `enable_prog_thread` argument ([#202387](https://github.com/pytorch/pytorch/pull/202387), [#205197](https://github.com/pytorch/pytorch/pull/205197))
- Fix Mooncake transfers in `torch.distributed._transport` sometimes never completing ([#203623](https://github.com/pytorch/pytorch/pull/203623))
- Retire Flight Recorder entries for coalesced P2P ops at batch completion ([#203539](https://github.com/pytorch/pytorch/pull/203539))
- Fix token-switch MoE dispatch crashes and offsets, and the `nccl4py` entry point ([#197194](https://github.com/pytorch/pytorch/pull/197194), [#200863](https://github.com/pytorch/pytorch/pull/200863))
- Fix the `nccl` backend registering every new CUDA caching-allocator segment with each NCCL communicator on its device, which slowed allocation. As with the previous `nccl` implementation, default-pool segments are registered only with `TORCH_NCCL_USE_TENSOR_REGISTER_ALLOCATOR_HOOK=1`, and an invalid value now warns instead of terminating the process ([#208215](https://github.com/pytorch/pytorch/pull/208215))
### performance
- Stop `get_future()` on `nccl` work from blocking the stream, restoring DDP overlap ([#204533](https://github.com/pytorch/pytorch/pull/204533))
- Place Mooncake transport host memory on its NUMA node ([#204113](https://github.com/pytorch/pytorch/pull/204113))
### docs
- Document process group hooks and the built-in hooks ([#201436](https://github.com/pytorch/pytorch/pull/201436))
- Add examples to the `reduce_scatter` docstring and fix misleading comments in distributed docstring examples ([#190935](https://github.com/pytorch/pytorch/pull/190935))
### devs
- Build NCCL EP for token-switch dispatch from `nccl-extensions` instead of nccl4py ([#199948](https://github.com/pytorch/pytorch/pull/199948), [#202459](https://github.com/pytorch/pytorch/pull/202459))
- Reimplement the `fake` backend in Python (removing C++ `c10d::FakeProcessGroup`); `init_process_group("fake")` works without importing the testing module, and collectives return `Work` instead of `FakeWork` ([#202141](https://github.com/pytorch/pytorch/pull/202141))
### not user facing
- Fix duplicate test class collection in distributed tests and shorten an RPC CUDA test delay ([#199865](https://github.com/pytorch/pytorch/pull/199865))
- Use `dist.get_backend_impl` to abort process groups in shrink tests ([#200372](https://github.com/pytorch/pytorch/pull/200372))
- Port `test_c10d_nccl.py` test cases to Intel GPUs ([#197182](https://github.com/pytorch/pytorch/pull/197182))
- Mark unused parameters in c10d C++ code ([#199462](https://github.com/pytorch/pytorch/pull/199462))
- Run Gloo DDP tests in one process ([#199521](https://github.com/pytorch/pytorch/pull/199521))
- Port the oneCCL API wrapper and helpers for the in-progress XCCL2 backend for Intel GPUs ([#199825](https://github.com/pytorch/pytorch/pull/199825))
- Query TorchComms backend availability dynamically in tests ([#194152](https://github.com/pytorch/pytorch/pull/194152))
- Assert `all_reduce` results in the shared distributed tests ([#203688](https://github.com/pytorch/pytorch/pull/203688))
- Add the XCCL work object, work queue and bootstrap for the in-progress XCCL2 backend ([#202810](https://github.com/pytorch/pytorch/pull/202810))
- Expose existing shared test skips at collection time ([#203626](https://github.com/pytorch/pytorch/pull/203626))
- Port the `ProcessGroupXCCL` declaration and engine helpers for the in-progress XCCL2 backend ([#202819](https://github.com/pytorch/pytorch/pull/202819))
- Port the XCCL2 engine lifecycle, point-to-point and reduction ops for the in-progress XCCL2 backend ([#203048](https://github.com/pytorch/pytorch/pull/203048))
- Move the nccl-legacy-only tests out of the OSS c10d test files ([#205548](https://github.com/pytorch/pytorch/pull/205548))
- Move `TokenSwitchMoRI` into its own module of the private `torch.distributed._token_switch` package and fix its `max_recv_tokens_per_rank` ([#206366](https://github.com/pytorch/pytorch/pull/206366))
- Keep the native process group alive for the lifetime of a token-switch routing handle, fixing `nccl_ep error: internal error` when a handle outlives its switch ([#204971](https://github.com/pytorch/pytorch/pull/204971))
- Reduce collective launch stalls in `nccl-legacy` with `TORCH_NCCL_DESYNC_DEBUG=1` (the legacy backend is not in OSS builds) ([#197318](https://github.com/pytorch/pytorch/pull/197318))
### security
