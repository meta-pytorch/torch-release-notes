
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## cuda
### bc breaking
- For a fixed seed, `exponential_` returns different samples on CUDA, and under `torch.compile` on every device ([#202464](https://github.com/pytorch/pytorch/pull/202464))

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
- A custom-allocator `torch.cuda.MemPool` used on a device other than the one current at its creation now raises instead of silently using `cudaMalloc` ([#206334](https://github.com/pytorch/pytorch/pull/206334))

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
### deprecation
### new features
- Add `MemPool.from_py_allocator` for Python allocator callbacks, and `torch.cuda.LocalizedAllocator` for one locality domain of a multi-domain GPU (`cuda.bindings` 13.4+) ([#199638](https://github.com/pytorch/pytorch/pull/199638), [#199127](https://github.com/pytorch/pytorch/pull/199127), [#200427](https://github.com/pytorch/pytorch/pull/200427), [#205928](https://github.com/pytorch/pytorch/pull/205928))
- Add `torch.cuda.execute_on_streams` to fork work across streams, including green-context ones, and join it ([#199128](https://github.com/pytorch/pytorch/pull/199128))
- Add `torch.cuda.HostMemPool` to route a thread's pinned host allocations to its own pool ([#200762](https://github.com/pytorch/pytorch/pull/200762))
- Add stream-ordered `GdsFile.load_storage_async`/`save_storage_async`; `load_storage`/`save_storage` now sync the current stream and return bytes moved ([#197571](https://github.com/pytorch/pytorch/pull/197571))
- Add Blackwell UE8M0 block scaling with packed MN x K4 scales to `torch.nn.functional.scaled_mm` ([#199528](https://github.com/pytorch/pytorch/pull/199528))
- Add `CUDAGraph.set_raw_cuda_graph_exec()` to install a user-instantiated executable graph ([#205608](https://github.com/pytorch/pytorch/pull/205608))
### improvements
- Add a cuBLASLt backend for `scaled_grouped_mm` with FP8 tensorwise, groupwise and Hopper block scaling ([#199525](https://github.com/pytorch/pytorch/pull/199525), [#199527](https://github.com/pytorch/pytorch/pull/199527))
- Reuse memory between CUDA graph captures and their conditional node bodies ([#192098](https://github.com/pytorch/pytorch/pull/192098))
- Make CUDA `median(dim)` and `nanmedian(dim)` deterministic, returning the first tied index ([#199947](https://github.com/pytorch/pytorch/pull/199947))
- Release the GIL during `UntypedStorage.copy_`; retry cuBLAS handle creation on allocation failure ([#200489](https://github.com/pytorch/pytorch/pull/200489), [#201732](https://github.com/pytorch/pytorch/pull/201732))
- Support `MemPool` with `cudaMallocAsync`, and report requested pinned allocation sizes in memory snapshots ([#192464](https://github.com/pytorch/pytorch/pull/192464), [#200426](https://github.com/pytorch/pytorch/pull/200426))
- Add `pci_bus_id`, `pci_device_id`, `pci_domain_id` to device-properties stubs ([#205597](https://github.com/pytorch/pytorch/pull/205597))
- Upgrade NVSHMEM to 3.8.0 ([#198406](https://github.com/pytorch/pytorch/pull/198406))
- Annotate the batched memcpy nodes that CUDA 13.5 can capture in CUDA graphs, so `torch.cuda.graph` kernel annotations cover them ([#205997](https://github.com/pytorch/pytorch/pull/205997))
### bug fixes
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
### performance
- Speed up CUDA permute copies and strided copies with a contiguous inner dimension ([#199710](https://github.com/pytorch/pytorch/pull/199710), [#199986](https://github.com/pytorch/pytorch/pull/199986))
- Speed up `index_copy` and `scatter`, plus `gather`, scans and `layer_norm`/`rms_norm` on short rows ([#201814](https://github.com/pytorch/pytorch/pull/201814), [#203249](https://github.com/pytorch/pytorch/pull/203249), [#199598](https://github.com/pytorch/pytorch/pull/199598), [#200593](https://github.com/pytorch/pytorch/pull/200593))
- Speed up the `torch._assert_async` kernel used by compiled graphs ([#204293](https://github.com/pytorch/pytorch/pull/204293))
- Ship precompiled Triton kernels for outer-product `bmm` on Hopper and Blackwell ([#196508](https://github.com/pytorch/pytorch/pull/196508))
  <!-- REVIEW: Confirm they ship in CUDA wheels. -->
- Reduce `scatter_add` CPU overhead when CuTeDSL is installed ([#202114](https://github.com/pytorch/pytorch/pull/202114))
- Avoid stalling other GPUs' pinned-memory work while emptying the pinned cache ([#200733](https://github.com/pytorch/pytorch/pull/200733))
### docs
- Document NVLink-C2C CUDA-to-CPU transfers and NVML locality limits; fix `get_rotating_buffer_size()` units ([#199737](https://github.com/pytorch/pytorch/pull/199737), [#199130](https://github.com/pytorch/pytorch/pull/199130), [#197422](https://github.com/pytorch/pytorch/pull/197422))
### devs
- Invalidate cached CuTeDSL kernels when `torch/_native/ops` sources change ([#200057](https://github.com/pytorch/pytorch/pull/200057))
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
