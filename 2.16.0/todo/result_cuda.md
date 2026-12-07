
# Release notes worksheet: cuda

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

## cuda
### bc breaking
- On CUDA, `Tensor.exponential_` now builds its float32, float16 and bfloat16 samples as `-log(1 - u)` directly from the raw random bits, so seeded results change for it and for everything built on it ([#202464](https://github.com/pytorch/pytorch/pull/202464))

  The old kernel computed `-log(u)` from an fp32 uniform `u`, which rounded away the input resolution near 1. It never returned samples below `2^-24` and skewed the samples just above that. This biased `torch.multinomial` with `num_samples=1` or `replacement=False` for rare categories: a category with probability `1e-8` was drawn at 0.05x its intended rate. The distribution is now accurate at both tails. The Philox offset each call consumes is unchanged, so other random ops keep their streams. float16 keeps its `2^-24` floor and float64 is unchanged. For a fixed seed, these now return different values on CUDA:
  - `Tensor.exponential_`
  - `torch.multinomial` with `num_samples=1` or `replacement=False`
  - `torch.nn.functional.gumbel_softmax`
  - the `Exponential`, `Weibull` and `Pareto` distributions

  `torch.compile` changes on every device, because Inductor decomposes `exponential_` through `torch._refs.exponential`, which now computes `-log1p(-u)`. Compiled float32 samples now top out at about 16.6, down from about 20.8, and still do not match eager values elementwise. Eager CPU results are unchanged. There is no option to restore the old values; regenerate any reference outputs that depend on seeded samples.

  Version 2.15:
  ```python
  >>> f = torch.compile(lambda x: x.exponential_())
  >>> torch.manual_seed(0); f(torch.empty(4))
  tensor([2.4294, 0.7888, 0.2376, 0.6844])
  ```

  Version 2.16:
  ```python
  >>> f = torch.compile(lambda x: x.exponential_())
  >>> torch.manual_seed(0); f(torch.empty(4))
  tensor([0.0922, 0.6058, 1.5538, 0.7020])
  ```
  <!-- REVIEW: The compiled CPU example was run; the eager CUDA change needs a GPU and was not run. -->
- `torch.cuda.gds.GdsFile.load_storage` and `save_storage` now wait for the current stream before the I/O, return the number of bytes transferred, and raise during CUDA graph capture ([#197571](https://github.com/pytorch/pytorch/pull/197571))

  cuFile and hipFile reads and writes are not ordered with respect to any stream, so a load or save could race with kernels still writing the storage. Both methods now synchronize the current stream of the storage's device first, then block until the I/O completes. Work on other streams still needs your own synchronization. They now return an `int` byte count instead of `None`; a count below `storage.nbytes()` means the end of the file was reached and does not raise. During graph capture they raise `RuntimeError: load_storage is not supported during CUDA graph capture` (or `save_storage`); move the I/O outside the captured region. On ROCm, storages larger than `2**31` bytes minus the page size now raise a `RuntimeError` instead of being silently truncated. For I/O that does not block the host, use the new `GdsFile.load_storage_async` and `GdsFile.save_storage_async`. They are enqueued on the current stream and return a 0-dim `int64` CPU tensor that holds the byte count once the stream has run. `gds_deregister_buffer` and `GdsFile.deregister_handle` wait for pending async I/O.

  Version 2.15:
  ```python
  >>> file = torch.cuda.gds.GdsFile(f, os.O_CREAT | os.O_RDWR)
  >>> torch.cuda.synchronize()  # needed so the save did not race with kernels writing src
  >>> file.save_storage(src.untyped_storage(), offset=0)  # returned None
  ```

  Version 2.16:
  ```python
  >>> file = torch.cuda.gds.GdsFile(f, os.O_CREAT | os.O_RDWR)
  >>> file.save_storage(src.untyped_storage(), offset=0)  # waits for the current stream
  4096
  >>> nbytes = file.load_storage_async(dest.untyped_storage())  # stream-ordered, returns at once
  >>> torch.cuda.current_stream().synchronize(); nbytes.item()
  4096
  ```
  <!-- REVIEW: Needs a GPU with cuFile or hipFile; behavior and error text come from the merged diff and the snippets were not run. -->
- `torch.cuda.use_mem_pool`, `CUDAGraph.capture_begin` and `torch.cuda.graph` now raise `RuntimeError: This memory pool has a custom allocator on device X and cannot route allocations on device Y. Create the pool while device Y is the current device.` when a `MemPool` with a custom allocator is used on a device other than the one that was current when it was created; previously those allocations silently bypassed the custom allocator and used `cudaMalloc`. Adds `MemPool.allocator_device` ([#206334](https://github.com/pytorch/pytorch/pull/206334))
### deprecation
### new features
- Add `torch.cuda.MemPool.from_py_allocator(alloc_fn, free_fn, use_on_oom=False, no_split=False)`, which backs a `MemPool` with Python callables `alloc_fn(size, device, stream)` and `free_fn(ptr, size, device, stream)`; the caching allocator splits the returned segments into blocks, so Python runs only once per segment ([#199638](https://github.com/pytorch/pytorch/pull/199638), [#200427](https://github.com/pytorch/pytorch/pull/200427))
- Add `torch.cuda.LocalizedAllocator`, which allocates physical memory on one locality domain of a multi-domain GPU for use with `torch.cuda.MemPool`; requires a CUDA driver and `cuda.bindings` 13.4 or newer ([#199127](https://github.com/pytorch/pytorch/pull/199127), [#205928](https://github.com/pytorch/pytorch/pull/205928))
- Add `torch.cuda.execute_on_streams(streams, fn, *inputs)`, which calls `fn` with each stream current, makes each stream wait for prior work on the caller's stream, and joins their work back to it; it accepts ordinary and green-context streams, across devices ([#199128](https://github.com/pytorch/pytorch/pull/199128))
- Add `torch.cuda.HostMemPool`, entered with `torch.cuda.use_mem_pool(host_pool)`, to route the current thread's pinned host allocations to a dedicated pool (e.g. per NUMA node) ([#200762](https://github.com/pytorch/pytorch/pull/200762))
- Add Blackwell packed MN x K4 (DeepSeek-style) UE8M0 block scaling at 1x32 and 1x128 granularity to `torch.nn.functional.scaled_mm` ([#199528](https://github.com/pytorch/pytorch/pull/199528))
- Add `torch.cuda.CUDAGraph.set_raw_cuda_graph_exec()` to install an executable graph that you instantiated yourself from `raw_cuda_graph()` (requires `keep_graph=True`) ([#205608](https://github.com/pytorch/pytorch/pull/205608))
### improvements
- Support the `torch.cuda.MemPool` lifecycle with the `backend:cudaMallocAsync` allocator, so pools can be created, entered and destroyed, which lets symmetric memory run with cudaMallocAsync; allocations still come from CUDA's default async pool ([#192464](https://github.com/pytorch/pytorch/pull/192464))
- Reuse freed memory between a CUDA graph capture and its conditional node bodies (IF/ELSE, WHILE and SWITCH), reducing the memory these graphs use ([#192098](https://github.com/pytorch/pytorch/pull/192098))
- Release the GIL during `UntypedStorage.copy_`, so a blocking CUDA-to-CPU storage copy no longer stalls other Python threads ([#200489](https://github.com/pytorch/pytorch/pull/200489))
- Retry cuBLAS handle creation after freeing cached memory when it fails with `CUBLAS_STATUS_ALLOC_FAILED` ([#201732](https://github.com/pytorch/pytorch/pull/201732))
- Add a cuBLASLt backend for `torch.nn.functional.scaled_grouped_mm` with tensorwise and groupwise FP8 scaling ([#199525](https://github.com/pytorch/pytorch/pull/199525))
- Support the Hopper DeepSeek block-scaling modes (1x128_1x128, 1x128_128x128, 128x128_1x128) in the cuBLASLt `scaled_grouped_mm` backend on sm90 ([#199527](https://github.com/pytorch/pytorch/pull/199527))
- Make `median(dim)` and `nanmedian(dim)` on CUDA and ROCm deterministic when the median value repeats: they return the index of the first occurrence, like `kthvalue`, and no longer raise the `torch.use_deterministic_algorithms` nondeterminism alert ([#199947](https://github.com/pytorch/pytorch/pull/199947))
- Upgrade NVSHMEM to 3.8.0 ([#198406](https://github.com/pytorch/pytorch/pull/198406))
- Report the requested, unrounded size of pinned host allocations in CUDA memory snapshots recorded with `torch.cuda.memory._record_memory_history(record_pinned_host_memory=True)`, so snapshots separate live bytes from power-of-two rounding ([#200426](https://github.com/pytorch/pytorch/pull/200426))
- Accept CuTeDSL 4.8.1 for PyTorch's native CuTeDSL kernel overrides; with 4.8.1 installed (for example as a FlashAttention 4 dependency) the overrides were not registered ([#201442](https://github.com/pytorch/pytorch/pull/201442))
- Ship ahead-of-time compiled Triton kernels for outer-product `torch.bmm` (`K == 1`) in float32 and bfloat16 on Hopper and Blackwell, so these calls no longer JIT-compile a Triton kernel on first use ([#196508](https://github.com/pytorch/pytorch/pull/196508))
  <!-- REVIEW: Check that the AOT kernels ship in the release CUDA wheels and route `torch.bmm` by default. -->
- Declare `pci_bus_id`, `pci_device_id` and `pci_domain_id` in the type stubs for `torch.cuda.get_device_properties()` results, so type checkers accept them ([#205597](https://github.com/pytorch/pytorch/pull/205597))
### bug fixes
- Fix silent wrong results and crashes from integer overflow on very large tensors in `adaptive_max_pool2d` ([#198496](https://github.com/pytorch/pytorch/pull/198496)), `max_pool3d` ([#202360](https://github.com/pytorch/pytorch/pull/202360)), and memory-efficient attention past 32-bit key, value and head offsets ([#203345](https://github.com/pytorch/pytorch/pull/203345))
- Support `torch.sort` and `torch.topk` on dimensions longer than `INT_MAX` ([#197470](https://github.com/pytorch/pytorch/pull/197470))
- Fix races that could give wrong or nondeterministic results: `nn.Embedding` backward with 2017 to 3072 indices when another process shares the GPU ([#199569](https://github.com/pytorch/pytorch/pull/199569)), and the memory-efficient attention backward on sm80 and newer, including head dim 128 ([#199775](https://github.com/pytorch/pytorch/pull/199775))
- Fix `dropout` on vectorized paths (aligned half/bfloat16, float64, misaligned inputs) consuming more random numbers than it reserved, so the next random op could reuse them; for a fixed seed, some masks and later random values change ([#202606](https://github.com/pytorch/pytorch/pull/202606))
- Fix half and bfloat16 atomic adds (for example `index_add_` and `scatter_add_`) turning a `-0.0` next to the target element into `+0.0` ([#203243](https://github.com/pytorch/pytorch/pull/203243))
- Fix elementwise ops that mix a shell dtype such as `torch.float4_e2m1fn_x2` with another dtype (for example `x_fp4 == True`) comparing raw bits or hitting a device-side assert on CUDA; they now raise `NotImplementedError: Casting from Bool to Float4_e2m1fn_x2 is not supported...` on every device, as CPU already did ([#205864](https://github.com/pytorch/pytorch/pull/205864))
- Fix `split_with_sizes_copy` crashing the process on empty inputs ([#199732](https://github.com/pytorch/pytorch/pull/199732))
- Fix `avg_pool2d` backward on channels-last float32, bfloat16 and float16 inputs failing with `too many resources requested for launch` on Blackwell and newer GPUs ([#200164](https://github.com/pytorch/pytorch/pull/200164))
- Fix `torch._weight_int4pack_mm` and `torch._convert_weight_to_int4pack` failing inside the kernel launch on GPUs older than sm_80; they now raise "requires a GPU with compute capability 8.0 or newer" ([#195697](https://github.com/pytorch/pytorch/pull/195697))
- Fix `torch.cuda.get_device_properties(i).clock_rate` and `.memory_clock_rate` returning the current device's value instead of device `i`'s ([#199969](https://github.com/pytorch/pytorch/pull/199969))
- Fix CUDA graphs with conditional nodes leaking their memory pool, which could then never be freed; a `CUDAPluggableAllocator`'s `release_pool` hook is now also called during capture, once per conditional node, so treat it as a reference-count decrement ([#201639](https://github.com/pytorch/pytorch/pull/201639))
- Fix a hang or crash when sharing CUDA tensors between processes if `torch.cuda.ipc_collect()` runs while a tensor is being exported ([#202131](https://github.com/pytorch/pytorch/pull/202131))
- Fix races when several threads create green-context stream pool streams at once ([#199129](https://github.com/pytorch/pytorch/pull/199129))
- Fix out-of-bounds reads of the mask in masked softmax backward ([#203045](https://github.com/pytorch/pytorch/pull/203045)), and out-of-range pointer arithmetic in `im2col`, `vol2col` and depthwise `conv3d` kernels near padding ([#203141](https://github.com/pytorch/pytorch/pull/203141)); results were unaffected
- Fix `cudaErrorCapturedEvent` from lazy CUDA RNG initialization during thread-local CUDA graph capture by preallocating graph-owned RNG state before capture ([#193993](https://github.com/pytorch/pytorch/pull/193993))
- Fix `CTCLoss` on CUDA failing with `CUDA error: too many resources requested for launch` for `float64` inputs with long targets ([#195870](https://github.com/pytorch/pytorch/pull/195870))
- Fix CUDA IPC import of tensors allocated with `expandable_segments:True` when the sender and receiver disagree on the handle type, and stabilize the IPC handle cache key ([#199985](https://github.com/pytorch/pytorch/pull/199985))
- Fix `torch.cuda.memory_snapshot(mempool_id=...)` leaving out the parts of an expandable segment that follow an unmapped hole. Such holes can appear after `torch.cuda.empty_cache()` releases blocks from a private pool ([#199845](https://github.com/pytorch/pytorch/pull/199845))
- Fix a deadlock between the GIL and the CUDA caching allocator lock when a custom `MemPool` allocator, such as a Python allocator callback, is in use: the caching allocator no longer calls the custom allocator's callbacks while it holds its lock ([#199637](https://github.com/pytorch/pytorch/pull/199637))
- Fix stale on-disk CuTeDSL kernels (such as the QuACK RMSNorm kernels) being reused after PyTorch's native operator sources change, by including `torch/_native/ops` in the kernel cache fingerprint ([#200057](https://github.com/pytorch/pytorch/pull/200057))
  <!-- REVIEW: confirm users could hit this (for example after upgrading PyTorch with a warm cache) rather than only developers editing torch/_native/ops. -->
- Raise `RuntimeError: A CUDA graph allocation was freed from an invalid conditional capture scope` when a conditional-node body capture frees memory allocated by an ancestor or sibling capture, instead of allowing an unsafe free ([#176657](https://github.com/pytorch/pytorch/pull/176657))
  <!-- REVIEW: Frees that used to be allowed now raise, so check whether this belongs in bc breaking; needs a CUDA 12.4+ GPU to run and `end_capture_to_conditional_node` is used mainly by the private cudagraph conditional-node HOP. -->
  <!-- REVIEW: module: cuda graphs; new TORCH_CHECK in the caching allocator -->
- Fix CUDA `index_put_` (including `accumulate=True` and deterministic mode) writing to the wrong elements, possibly out of bounds, for contiguous tensors with an arbitrary stride on a size-1 dimension ([#203889](https://github.com/pytorch/pytorch/pull/203889))
- Fix CUDA `embedding_renorm_` and `embedding(..., max_norm=...)` computing wrong norms and writing outside the view for weights whose row stride differs from their column count, such as column slices, and illegal memory accesses for zero-width weights ([#203890](https://github.com/pytorch/pytorch/pull/203890))
- Fix CUDA `adaptive_avg_pool2d` returning wrong values, and possibly reading out of bounds, for contiguous `(B, 1, H, W)` inputs whose channel stride is not `H * W` ([#203891](https://github.com/pytorch/pytorch/pull/203891))
- Fix `c10::Event` destruction creating a CUDA primary context on a device that had none ([#204542](https://github.com/pytorch/pytorch/pull/204542))
- Fix CUDA graph capture being invalidated when the caching allocator frees cached segments during capture: an allocation that fails under `max_split_size_mb` now raises `torch.OutOfMemoryError` and keeps the pool's segments, and garbage collection (`garbage_collection_threshold`) no longer runs while a stream is capturing ([#206113](https://github.com/pytorch/pytorch/pull/206113), [#206114](https://github.com/pytorch/pytorch/pull/206114))
- Fix `c10::GetAllocator(kCUDA)` and `c10::getDeviceAllocator(kCUDA)` returning the native caching allocator after a pluggable allocator is installed with `torch.cuda.memory.change_current_allocator` ([#205269](https://github.com/pytorch/pytorch/pull/205269))
### performance
- Speed up `torch.cumsum` and other scans on tensors with many short rows, removing a slowdown above 4096 rows ([#199598](https://github.com/pytorch/pytorch/pull/199598))
- Speed up `index_copy` and `scatter` copies with vectorized kernels, about 2x to 2.7x for slices of 256 bytes or more ([#201814](https://github.com/pytorch/pytorch/pull/201814)), and `torch.gather` on short rows, up to 3.7x ([#203249](https://github.com/pytorch/pytorch/pull/203249))
- Speed up same-dtype copies of 4 MiB or more whose innermost dimension is contiguous but whose layout is not, such as `x.permute(0, 2, 1, 3).contiguous()` or writes into padded buffers, by 2x to 7x ([#199986](https://github.com/pytorch/pytorch/pull/199986))
- Speed up `layer_norm` and `rms_norm` forward on narrow rows, up to about 9x for rows of 64 elements ([#200593](https://github.com/pytorch/pytorch/pull/200593))
- Stop emptying the pinned host memory cache from stalling pinned-memory copies and allocations on other GPUs while `cudaFreeHost` waits ([#200733](https://github.com/pytorch/pytorch/pull/200733))
- Speed up CUDA copies for permutes that move the innermost dimension, such as batched `[B, C, L] <-> [B, L, C]` transposes, NCHW to NHWC, and 4D and 5D permutes, by extending the tiled transpose kernel from 2D to N-dimensional copies: 1.7-3x faster on H100 (up to 25x for some 4D permutes) and 1.5-6x faster on GB200 ([#199710](https://github.com/pytorch/pytorch/pull/199710))
- Speed up the CUDA kernel behind `torch._assert_async`, used for runtime assertions in compiled and exported graphs, by 2.0-2.2x on A100 and H100 and 5.7-9.0x on Blackwell ([#204293](https://github.com/pytorch/pytorch/pull/204293))
- Reduce the CPU overhead of CUDA `scatter_add` on its CuTeDSL/TMA kernel path by caching eligibility checks and the SM count (52.9 us to 22.1 us per call on B200) ([#202114](https://github.com/pytorch/pytorch/pull/202114))
  <!-- REVIEW: Check whether the torch._native scatter_add path is on by default in 2.16. If it is opt-in, say how users enable it. -->
### docs
- Document that the NVML-based locality support query does not account for attaching to MPS later ([#199130](https://github.com/pytorch/pytorch/pull/199130))
- Fix the `torch.cuda.tunable.get_rotating_buffer_size()` docstring, which said kilobytes; it returns bytes ([#197422](https://github.com/pytorch/pytorch/pull/197422))
- Document CUDA-to-CPU transfers on NVLink-C2C systems (Grace Hopper, Grace Blackwell), including reusing pinned CPU buffers instead of calling `tensor.cpu()` every step ([#199737](https://github.com/pytorch/pytorch/pull/199737))
### devs
### not user facing
- Clean up dead code ([#204259](https://github.com/pytorch/pytorch/pull/204259))
- Delete the never-instantiated apply1 machinery in CUDAApplyUtils ([#195676](https://github.com/pytorch/pytorch/pull/195676))
- Fix warning in CUDA build about unused static function ([#204091](https://github.com/pytorch/pytorch/pull/204091))
- Migrate the private `torch.cuda._use_uvm` pool to the Python allocator API ([#199639](https://github.com/pytorch/pytorch/pull/199639))
- Add the private `torch.cuda.memory._restore_expandable_segments` to recreate expandable segments at recorded addresses, a step toward CUDA graph deserialization ([#199076](https://github.com/pytorch/pytorch/pull/199076))
- Fix `torch.cuda._sleep` durations on gfx12 GPUs by using the wall clock ([#202591](https://github.com/pytorch/pytorch/pull/202591))
  <!-- REVIEW: label `release notes: cuda`; private test helper, owner may promote to bug fixes -->
- Route the opt-in ordered `sum`/`prod` CuTeDSL overrides (enabled with `PYTORCH_SUM_INNER_TREE=1`) through the shared inner-tree reduction kernel ([#195062](https://github.com/pytorch/pytorch/pull/195062))
### security
