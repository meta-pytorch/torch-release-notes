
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## distributed (c10d)
### bc breaking
- Remove the legacy `TCPStore` server backend; `use_libuv=False` is now ignored and deprecated ([#204261](https://github.com/pytorch/pytorch/pull/204261))

  libuv has been the default `TCPStore` backend since 2.4 and is now the only one. `use_libuv=False` (the Python argument, the `?use_libuv=0` init-method URL parameter, the `USE_LIBUV=0` environment variable, and C++ `TCPStoreOptions::useLibUV = false`) no longer selects the legacy backend. It emits a once-per-process `FutureWarning` (`TORCH_WARN_ONCE` for C++ callers), which fails under `-W error::FutureWarning`, and `TCPStore.libuvBackend` is always `True`. No removal version is set for the option.

  Code that forced the legacy backend now gets libuv's size limits: keys are capped at 8 KiB (including the store prefix), values at 8 MiB and multi-key requests at 128K keys. On an oversized request the server closes the connection. Because `set`, `multi_set`, `append` and `queue_push` do not wait for a reply, an oversized `set` may appear to succeed while the key is lost, and the next call that reads a reply raises `DistNetworkError`; the client does not reconnect. Keep keys and values under these limits, for example by storing large payloads elsewhere and putting a reference in the store. The C++ internals `c10d::detail::create_tcpstore_backend` and the installed headers `UnixSockUtils.hpp` and `WinSockUtils.hpp` are removed, and `TCPStore`'s class layout changed.

  Version 2.15:
  ```python
  >>> store = dist.TCPStore("127.0.0.1", 0, 1, True, use_libuv=False)
  >>> store.libuvBackend
  False
  >>> store.set("k" * 9000, "v")
  >>> store.get("k" * 9000)
  b'v'
  ```

  Version 2.16:
  ```python
  >>> store = dist.TCPStore("127.0.0.1", 0, 1, True, use_libuv=False)
  FutureWarning: TCPStore use_libuv=False (USE_LIBUV=0, ?use_libuv=0) is deprecated and ignored since PyTorch 2.16: libuv is the only backend. Remove the option to silence this warning.
  >>> store.libuvBackend
  True
  >>> store.set("k" * 9000, "v")
  >>> store.get("k" * 9000)
  torch.distributed.DistNetworkError: Connection reset by peer
  ```
- Reimplement the test-only `fake` process group backend in Python ([#202141](https://github.com/pytorch/pytorch/pull/202141))

  `FakeProcessGroup` now lives in `torch.distributed._backends.fake` and is built on `dist.BackendBase`, so changing its behavior no longer needs a C++ rebuild. `torch.testing._internal.distributed.fake_pg` re-exports it, and `torch._C._distributed_c10d.FakeProcessGroup` is now an alias for the Python class. Collectives on a fake group return a plain `Work` instead of `FakeWork`; code that checks for `FakeWork` must check for `Work` instead. C++ code that uses `c10d::FakeProcessGroup` from the installed headers no longer compiles; `FakeWork` remains.

  Version 2.15:
  ```python
  >>> from torch.testing._internal.distributed.fake_pg import FakeStore
  >>> dist.init_process_group("fake", rank=0, world_size=2, store=FakeStore())
  >>> type(dist.all_reduce(torch.ones(2), async_op=True))
  <class 'torch._C._distributed_c10d.FakeWork'>
  >>> torch._C._distributed_c10d.FakeProcessGroup
  <class 'torch._C._distributed_c10d.FakeProcessGroup'>
  ```

  Version 2.16:
  ```python
  >>> type(dist.all_reduce(torch.ones(2), async_op=True))
  <class 'torch.distributed.distributed_c10d.Work'>
  >>> torch._C._distributed_c10d.FakeProcessGroup
  <class 'torch.distributed._backends.fake.FakeProcessGroup'>
  ```
- Remove process group completion hooks; Flight Recorder now retires entries from each collective's result future ([#203328](https://github.com/pytorch/pytorch/pull/203328))

  The read-only properties `ProcessGroup.supports_completion_hooks` and `Backend.supports_completion_hooks`, added in 2.15, are removed and now raise `AttributeError`. The C++ `supportsCompletionHooks`, `registerCompletionHook`, `unregisterCompletionHook`, `getCompletionKey`, `CompletionHook` and `CompletionHookArgs` are removed; out-of-tree backends must drop overrides and calls of them. Out-of-tree backends that want Flight Recorder entries retired on completion, with `duration_ms`, must override the new virtuals `Work::hasFutureResult()` and `Backend::collectivesTimingEnabled()` (both default to false). Other behavior changes:
  - `Work.get_future_result()` on a work type that does not support it raises `NotImplementedError` instead of `RuntimeError`. `NotImplementedError` is a `RuntimeError` subclass, so `except RuntimeError` still matches.
  - With the `nccl` backend, works still queued when the process group is shut down or reconfigured now finish as timed out or failed, so their result futures complete without being polled. After a reconfigure, `wait()` on such a work now raises `DistBackendError` where it could previously report success.
  - Flight Recorder entries for coalesced point-to-point ops (for example `batch_isend_irecv`) on the `nccl` backend read "scheduled" instead of "completed", and groups that run only such ops no longer advance `last_completed_collective`.
  - With collective timing enabled, Flight Recorder keeps the last timed op's `Work` and output tensors alive until the group's next op.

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
  <!-- REVIEW: the property removal was run on a CPU fake group; the nccl shutdown/reconfigure and Flight Recorder changes need GPUs and were taken from the PR description. -->
- Replace `torch.distributed._transport.new_transport_rank` with the method `Transport.connect_rank(peer_rank, *, store=None, rank=None, tag, timeout=None)`, which connects one transport to many ranks through a Store; importing `new_transport_rank` now raises `ImportError: cannot import name 'new_transport_rank' from 'torch.distributed._transport'`. Migrate `new_transport_rank(backend, device, store=store, peer_rank=p, rank=r, bootstrap_timeout=t, **kwargs)` to `t = new_transport(backend, device, **kwargs); t.connect_rank(p, store=store, rank=r, tag=backend.lower(), timeout=t)`; unlike before, a failed `connect_rank` does not close the transport (import error verified on 2.15/2.16 CPU builds; the connect itself not run) ([#202670](https://github.com/pytorch/pytorch/pull/202670))
- Remove `torch.distributed.config.use_torchcomms` and the `TORCH_DISTRIBUTED_USE_TORCHCOMMS` environment variable; external communicator libraries such as TorchComms now register through the `torch.distributed.backends` entry point group, so select them by backend name. In 2.16 reading or setting the config raises `AttributeError: torch.distributed.config.use_torchcomms does not exist` (verified on CPU with 2.15.0 and the 2.16 RC). `split_group` now also rejects `encryption_psk` for non-NCCL parents instead of silently dropping it ([#205741](https://github.com/pytorch/pytorch/pull/205741))
- Remove the legacy `ProcessGroupNCCL` implementation from OSS builds: the `nccl-legacy` backend is gone, `TORCH_DIST_USE_NCCL2=0` has no effect, `dist.ProcessGroupNCCL` is the nccl2 implementation, and the `ProcessGroupNCCL(store, rank, size, timeout=...)` constructor is removed in favor of `Options._timeout` ([#205374](https://github.com/pytorch/pytorch/pull/205374))
### deprecation
- Deprecate all of `torch.distributed.nn.functional`: `gather`, `scatter`, `reduce`, `all_to_all` and `_all_gather_base` now emit a `FutureWarning` such as `torch.distributed.nn.functional.reduce is deprecated, use torch.distributed.functional_collectives.all_reduce instead.`, as `broadcast`, `reduce_scatter`, `all_gather`, `all_to_all_single` and `all_reduce` already did; use `torch.distributed.functional_collectives`, which supports autograd and `torch.compile` (2.15: `F.reduce(t, dst=0)` gave no warning; 2.16: the warning above, verified on the `fake` backend) ([#200480](https://github.com/pytorch/pytorch/pull/200480))
### new features
- Add per-collective NCCL configuration: the `nccl` and `nccl-lazy` backends accept a keyword-only `config` (for example `nccl.core.NCCLCollConfig(max_ctas=4, alg_selection="ring")`) on `all_reduce`, `broadcast`, `all_gather`, `reduce_scatter` and other collectives; requires NCCL 2.31+ and nccl4py 0.5.0+ ([#194826](https://github.com/pytorch/pytorch/pull/194826))
- Support per-collective NCCL configs in functional collectives, `torch.compile` and `torch.export` ([#199224](https://github.com/pytorch/pytorch/pull/199224))
- Add the public `torch.distributed.functional_collectives` module, which re-exports `all_reduce`, `all_reduce_coalesced`, `all_gather_single`, `all_gather_single_coalesced`, `reduce_scatter_single`, `reduce_scatter_single_coalesced`, `all_to_all_single`, `broadcast`, `permute_tensor`, `wait_tensor`, `wait_tensors` and `AsyncCollectiveTensor` from the private `torch.distributed._functional_collectives`, which keeps working ([#200479](https://github.com/pytorch/pytorch/pull/200479))
- Add an optional Mooncake backend to the experimental `torch.distributed._transport` API, using RDMA by default ([#202780](https://github.com/pytorch/pytorch/pull/202780))
- Add opt-in mutual TLS to `TCPStore` (64-bit Linux, OpenSSL 1.1.1+ loaded at runtime), configured with `tls_cert`, `tls_key` and `tls_ca` or `TORCH_TCPSTORE_TLS_CERT`/`_KEY`/`_CA` ([#204159](https://github.com/pytorch/pytorch/pull/204159))
- Add TLS 1.3 pre-shared-key authentication to `TCPStore` (`tls_psk`, `tls_psk_file`, `TORCH_TCPSTORE_TLS_PSK`, `TORCH_TCPSTORE_TLS_PSK_FILE`) and `TORCH_TCPSTORE_TLS_REQUIRE=1` to forbid plaintext stores ([#204294](https://github.com/pytorch/pytorch/pull/204294))
- Add peer notifications to the experimental `torch.distributed._transport` API: `send_notification`, a `notification=` argument on `read`/`write`, and `poll_notifications`/`wait_notifications`, implemented for the Mooncake transport ([#204136](https://github.com/pytorch/pytorch/pull/204136))
- Implement peer notifications for the experimental NIXL transport in `torch.distributed._transport` (payloads up to 4 KiB) ([#204249](https://github.com/pytorch/pytorch/pull/204249))
- Support `NCCLSymmetricMemory` on ROCm with RCCL 2.30.4 or newer; allocating during CUDA graph capture needs RCCL 2.30.7. Also fix NCCL symmetric-memory reduce-scatter silently returning wrong data on CUDA for blocks larger than 65535 rows; it now raises an error ([#192524](https://github.com/pytorch/pytorch/pull/192524))
### improvements
- Reuse NVSHMEM teams after their process group is destroyed instead of holding them until process exit, so repeatedly creating and destroying process groups no longer exhausts `NVSHMEM_MAX_TEAMS` ([#196349](https://github.com/pytorch/pytorch/pull/196349))
- Enable the native async tensor-parallel path of `fused_all_gather_matmul` on ROCm (MI300X and MI355X) ([#177961](https://github.com/pytorch/pytorch/pull/177961))
- Raise a clear error when symmetric memory allocation or a first `rendezvous()` runs during CUDA graph capture, instead of a bare `cudaErrorStreamCaptureUnsupported`; allocate and rendezvous eagerly before capture ([#197857](https://github.com/pytorch/pytorch/pull/197857))
- Accept an optional `group_name` in the NCCL symmetric memory ops `nccl_put`, `nccl_get`, `nccl_put_with_signal` and `nccl_wait_for_signal` so they work on any group, and expose a symmetric memory handle's group as `group_name` ([#199972](https://github.com/pytorch/pytorch/pull/199972))
- Expose `ProcessGroupNCCL.NCCLConfig.nvls_host_mode` to disable host-side NVLS components (requires NCCL 2.32.3+) ([#200335](https://github.com/pytorch/pytorch/pull/200335))
- Implement the Triton `reduce` device function on ROCm through rocSHMEM, raising the minimum rocSHMEM version from 3.3.0 to 3.5.0 ([#200202](https://github.com/pytorch/pytorch/pull/200202))
- Let Python subclasses of `dist._Work` override `is_completed`, `synchronize`, `source_rank`, `result` and `block_current_stream`; work from a Python backend no longer always reports `is_completed()` as `False`, and `recv(src=None)` can get the source rank ([#200849](https://github.com/pytorch/pytorch/pull/200849))
- Tag NCCL collective kernels with collective metadata (collective name, process group, sequence number, sizes, dtype) in `torch.cuda.graph(enable_annotations=True)` captures and Cuspy profiler traces, as eager Kineto traces already do ([#199221](https://github.com/pytorch/pytorch/pull/199221))
- Add differentiable functional `reduce`, `gather` and `scatter` collectives (`_c10d_functional.reduce/gather/scatter`) with `torch.compile` support, as replacements for `torch.distributed.nn.functional` ([#200881](https://github.com/pytorch/pytorch/pull/200881))
- Add autograd support to functional `broadcast` ([#200882](https://github.com/pytorch/pytorch/pull/200882))
- Support `register_mem_pool` and `deregister_mem_pool` on the `nccl-lazy` backend ([#201432](https://github.com/pytorch/pytorch/pull/201432))
- Support `avg` in functional `reduce_scatter_tensor` backward and `product` in functional `all_reduce` backward ([#200880](https://github.com/pytorch/pytorch/pull/200880))
- Support `topk_weights` gradients in the experimental token-switch MoE dispatch API on the NCCL backend ([#201642](https://github.com/pytorch/pytorch/pull/201642))
- Preserve Python subclasses of `Backend.Options` across `split_group` and merges, and add `__copy__`/`__deepcopy__` to `Backend.Options` ([#202176](https://github.com/pytorch/pytorch/pull/202176))
- Add `slice(offset, length)` and `[a:b]` byte-range slicing to `MemoryView` and `RemoteBuffer` in the experimental `torch.distributed._transport` API ([#202535](https://github.com/pytorch/pytorch/pull/202535))
- Allow one experimental `torch.distributed._transport` endpoint to connect to multiple peers; `connect()` adds a peer instead of rejecting a second connection ([#202536](https://github.com/pytorch/pytorch/pull/202536))
- Add slicing and multi-peer support to the Mooncake transport, and fail only the affected `Work` when a transfer fails instead of the whole transport ([#203461](https://github.com/pytorch/pytorch/pull/203461))
- Add Python GC counts and a monotonic timestamp to collective fingerprint diagnostics under `TORCH_DISTRIBUTED_DEBUG=DETAIL` ([#194421](https://github.com/pytorch/pytorch/pull/194421))
- Make `get_future_result()` on fake-backend work return a completed `SUCCESS` future instead of raising `NotImplementedError` ([#203540](https://github.com/pytorch/pytorch/pull/203540))
- Let Python `dist.Work` subclasses override `get_future_result` ([#203541](https://github.com/pytorch/pytorch/pull/203541))
- Implement `get_future_result()` for Gloo work, which raised `NotImplementedError` ([#203542](https://github.com/pytorch/pytorch/pull/203542))
- Fire process group pre/post hooks for `split_group`, `new_window` and `reconfigure`; add `HookOpName.RECONFIGURE` and `PostHookArgs.group`/`PostHookArgs.window` ([#203543](https://github.com/pytorch/pytorch/pull/203543))
- Record Gloo collectives through `FlightRecorderHook` like other non-NCCL backends, and add `PreHookArgs.device` so barriers on mixed `cpu:gloo,cuda:...` groups are filed under the right backend ([#203544](https://github.com/pytorch/pytorch/pull/203544))
- Build the libuv `TCPStore` backend on Windows and in builds without TensorPipe; Windows now uses it by default, so `TCPStore()` and torchrun no longer need `use_libuv=False` there ([#204260](https://github.com/pytorch/pytorch/pull/204260))
- Add `ProcessGroupNCCL.Options.encryption_psk` to enable NCCL's TLS 1.3 PSK encryption of its TCP sockets in the `nccl` backend (NCCL 2.32.3+; not supported by `nccl-legacy` or on ROCm) ([#204291](https://github.com/pytorch/pytorch/pull/204291))
- Support fabric handles for expandable-segment IPC on ROCm 10.0+ GPUs connected over UALink, which lifts the per-process file-descriptor limit on exported segments ([#204073](https://github.com/pytorch/pytorch/pull/204073))
- Support fabric-handle exchange in symmetric memory rendezvous on ROCm 10.0+ GPUs connected over UALink, so that ranks in separate containers can rendezvous ([#202830](https://github.com/pytorch/pytorch/pull/202830))
### bug fixes
- Fix the pybind11 `FutureWarning` about an old-style placement-new `__init__` when constructing `TCPStore`, which raised an error under `PYTHONWARNINGS=error` ([#205863](https://github.com/pytorch/pytorch/pull/205863))
- Fix `Store.barrier` ignoring a timeout set with `set_timeout()` on a `PrefixStore` and waiting for the 300 s default instead ([#201558](https://github.com/pytorch/pytorch/pull/201558))
- Fix a deadlock, or an early return from `barrier()`, when the symmetric memory multimem barrier and `put_signal`/`wait_signal` are used on the same channel ([#199618](https://github.com/pytorch/pytorch/pull/199618))
- Fix infinite recursion when reading a capability property (`supports_coalescing`, `supports_splitting`, `supports_shrinking`, `supports_reconfigure`, `supports_window`, `options`, ...) on a Python subclass of the c10d `Backend` that does not override it ([#199924](https://github.com/pytorch/pytorch/pull/199924))
- Fix `NCCL Revoke failed: NCCL operation in progress` in the `nccl` backend by waiting for a nonblocking communicator revoke to finish ([#197467](https://github.com/pytorch/pytorch/pull/197467))
- Fix Python subclasses of the c10d `Backend` so that C++ callers reach their overrides of `gather_single` (`gather_into_tensor`), `register_abort_hook`, `unregister_abort_hook`, `allocate_tensor`, `_add_ephemeral_timeout` and `supports_abort_hooks` ([#200207](https://github.com/pytorch/pytorch/pull/200207))
- Fix a work-registry leak, and a segfault in `split_group` on ranks outside the new group, for process groups backed by a Python `Backend` subclass ([#200252](https://github.com/pytorch/pytorch/pull/200252))
- Raise a descriptive error instead of `CUDA_ERROR_ILLEGAL_ADDRESS` when getting NCCL symmetric memory device pointers with NCCL older than 2.28 ([#185227](https://github.com/pytorch/pytorch/pull/185227))
- Fix a segfault in `ProcessGroupNCCL` `split_group` on ranks outside the new group when the parent group has not created its communicator yet ([#200680](https://github.com/pytorch/pytorch/pull/200680))
- Fix a hang in `shrink_group` with `SHRINK_ABORT` on NCCL 2.31.2+ by aborting the parent group on the surviving ranks instead of destroying it ([#194775](https://github.com/pytorch/pytorch/pull/194775))
- Fix `dist.broadcast` of FP8 tensors applying the pre-sm90 `uint8` workaround on sm90+ GPUs instead of older ones, and skip the workaround on HPU ([#189348](https://github.com/pytorch/pytorch/pull/189348))
- Fix a GPU memory leak when a CUDA symmetric memory `rendezvous` fails validation ([#200021](https://github.com/pytorch/pytorch/pull/200021))
- Fix a leak of CUDA symmetric memory peer pointer tables on repeated allocation and rendezvous ([#200738](https://github.com/pytorch/pytorch/pull/200738))
- Fix a possible hang in the `nccl` backend after a collective launch times out on a nonblocking communicator: the communicator is now revoked and reports the error ([#199429](https://github.com/pytorch/pytorch/pull/199429))
- Fix a race in the `nccl` backend where `reconfigure()` and the watchdog could revoke the same communicator concurrently ([#199237](https://github.com/pytorch/pytorch/pull/199237))
- Make the `nccl` backend honor a user-supplied `comm_name` and default the NCCL communicator name to `<pg_desc>:<pg_uid>`, as `nccl-legacy` does; `Backend.Options` now carries `group_desc` ([#199590](https://github.com/pytorch/pytorch/pull/199590))
- Fix communicator teardown hangs in `shutdown()` with NCCL/RCCL 2.31+ by finalizing all communicators in one NCCL group, and release TorchComms communicators and NVSHMEM team pools in `_abort_process_group()` ([#200673](https://github.com/pytorch/pytorch/pull/200673))
- Fix a leak of one virtual address range per CUDA symmetric memory allocation, peer mapping and multicast mapping ([#201842](https://github.com/pytorch/pytorch/pull/201842))
- Fix `cudaErrorStreamCaptureMerge` with the `nccl` backend in nested CUDA graph captures, such as more than 32 nested `torch.cond` calls ([#199439](https://github.com/pytorch/pytorch/pull/199439))
- Fix `split_group` rejecting a group created with `new_group(..., device_id=...)` with `Parent process group backend is not initialized` ([#202072](https://github.com/pytorch/pytorch/pull/202072))
  <!-- REVIEW: label `release notes: distributed (c10d)`; the check came from #195758, which shipped in 2.15 -->
- Fix resource leaks when CUDA symmetric memory allocation fails partway through setup ([#201284](https://github.com/pytorch/pytorch/pull/201284))
- Fix `FakeProcessGroup` collectives bumping the version counter of their output tensors, which made backward fail with `modified by an inplace operation` when a collective refilled a tensor saved for backward ([#201606](https://github.com/pytorch/pytorch/pull/201606))
- Fix a crash in `split_group` and `merge_remote_group` for Python `Backend` subclasses whose `options` property returns `None` ([#202194](https://github.com/pytorch/pytorch/pull/202194))
- Fix a completed NIXL transport `Work` appearing pending while another thread holds the transport lock, which caused timeouts or `get_future` errors ([#202387](https://github.com/pytorch/pytorch/pull/202387))
- Fix memory ordering in symmetric memory all-reduce so peers do not read inputs before they are published, which gave wrong two-shot results on ROCm ([#201259](https://github.com/pytorch/pytorch/pull/201259))
- Fix possible deadlocks in the NCCL symmetric memory ops `nccl_reduce_scatter_offset` and `nccl_all_to_all_nd` when ranks issue them in different stream orders, and keep per-group ordering across CUDA graph captures ([#199418](https://github.com/pytorch/pytorch/pull/199418))
- Fix wrong rocSHMEM 2D all-to-all-v offsets on wave32 AMD GPUs (gfx11, gfx12, gfx1250) ([#202590](https://github.com/pytorch/pytorch/pull/202590))
- Fix a deadlock in `dist.barrier(async_op=True).block_current_stream()` with the `nccl` backend ([#202783](https://github.com/pytorch/pytorch/pull/202783))
- Fix Flight Recorder recording coalesced point-to-point ops in the `nccl` backend (including `batch_isend_irecv`) as scheduled but never completed ([#203539](https://github.com/pytorch/pytorch/pull/203539))
- Fix a CUDA illegal address when reusing a token-switch NCCL group and wrong window offsets in zero-copy dispatch/combine ([#197194](https://github.com/pytorch/pytorch/pull/197194))
- Fix a stack overflow (segfault) or leaked socket in symmetric memory when `TMPDIR` is too long for an IPC socket path; it now raises an error asking for a shorter `TMPDIR` ([#204252](https://github.com/pytorch/pytorch/pull/204252))
- Always run the NIXL progress thread so one-sided transfers no longer hang on the passive peer; this removes the `enable_prog_thread` argument of the experimental `NIXLTransport` ([#205197](https://github.com/pytorch/pytorch/pull/205197))
  <!-- REVIEW: label `release notes: distributed (c10d)`; fixes #205143; the removed kwarg is on the experimental `torch.distributed._transport` API listed in the 2.15 notes, so the owner may want it under bc breaking -->
- Fix `gather_single` on the `nccl` (nccl2) backend for multidimensional and channels-last inputs ([#205316](https://github.com/pytorch/pytorch/pull/205316))
- Fix symmetric memory under-allocating storage for strided tensors with gaps between elements ([#205273](https://github.com/pytorch/pytorch/pull/205273))
- Fix a synchronous `barrier()` on the `nccl` (nccl2) backend returning early on ranks whose current CUDA device differs from the communicator's device ([#205578](https://github.com/pytorch/pytorch/pull/205578))
- Fail pending asynchronous work from a retired communicator during `nccl` (nccl2) reconfiguration instead of reporting it as successful with incomplete output ([#198873](https://github.com/pytorch/pytorch/pull/198873))
- Fix a deadlock in the Gloo backend between its worker thread and the GIL when collectives run with the Python dispatcher enabled, e.g. hangs during `torch.compile` ([#206050](https://github.com/pytorch/pytorch/pull/206050))
- Fix garbage IP addresses and byte-swapped ports in store and socket log messages after a failed reverse DNS lookup ([#205933](https://github.com/pytorch/pytorch/pull/205933))
- Fix an intermittent deadlock on ROCm when capturing `nccl` (nccl2) collectives into a CUDA graph ([#206476](https://github.com/pytorch/pytorch/pull/206476))
- Fix symmetric memory rendezvous failing with `hipMemImportFromShareableHandle failed: invalid argument` on ROCm 7.0.x runtimes that take the file descriptor by value ([#205968](https://github.com/pytorch/pytorch/pull/205968))
- Fix hangs in NVSHMEM Triton device-side reductions and signal operations: the reductions now cooperate across threads in a block, and `NVSHMEM_SIGNAL_SET` and `NVSHMEM_SIGNAL_ADD` now have the correct values ([#201446](https://github.com/pytorch/pytorch/pull/201446))
- Fix the `nccl4py` process group backend entry point in `pyproject.toml`, which named the nonexistent module `torch.distributed.nccl4py_backend` instead of `torch.distributed._nccl4py` ([#200863](https://github.com/pytorch/pytorch/pull/200863))
### performance
- Reduce collective launch stalls in `nccl-legacy` with `TORCH_NCCL_DESYNC_DEBUG=1` by coalescing the watchdog's store writes outside its lock ([#197318](https://github.com/pytorch/pytorch/pull/197318))
- Register Mooncake transport host memory with its detected NUMA node so transfers use local NICs (requires Mooncake 0.3.14+) ([#204113](https://github.com/pytorch/pytorch/pull/204113))
- Stop `get_future()` on `nccl` backend work from blocking the current stream, restoring DDP's overlap of backward compute and gradient all-reduce (about 17% faster on one MI355X workload) ([#204533](https://github.com/pytorch/pytorch/pull/204533))
### docs
- Document process group pre/post/abort hooks and the built-in `FlightRecorderHook`, `NanCheckHook` and `HealthCheckHook` ([#201436](https://github.com/pytorch/pytorch/pull/201436))
### devs
- Build NCCL EP for the token-switch MoE dispatch API from an explicit `NCCL_EP_SOURCE_DIR` instead of nccl4py, and package its JIT headers ([#199948](https://github.com/pytorch/pytorch/pull/199948))
- Pin NCCL EP to the `nccl-extensions` v0.1.0 release and load `libnccl_ep.so` from `nccl-extensions` at runtime instead of nccl4py ([#202459](https://github.com/pytorch/pytorch/pull/202459))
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
### security
- Block the `traceback` and `linecache` modules in the `weights_only` unpickler, closing an arbitrary file read through `torch.load(weights_only=True)`; allowlist entries from blocklisted modules are now ignored ([#200797](https://github.com/pytorch/pytorch/pull/200797))
  <!-- REVIEW: label `release notes: distributed (c10d)`; the fix is in `torch.load`, so the owner may prefer python_frontend -->
