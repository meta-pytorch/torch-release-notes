
# Release notes worksheet: distributed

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

## distributed
### bc breaking
- The symmetric memory ops `torch.ops.symm_mem.fused_all_gather_scaled_matmul` and `torch.ops.symm_mem.fused_scaled_matmul_reduce_scatter` now take explicit scaling and swizzle types and no longer take `result_scales`/`result_scale` ([#205965](https://github.com/pytorch/pytorch/pull/205965), [#205967](https://github.com/pytorch/pytorch/pull/205967))

  Both ops now call `aten._scaled_mm_v2` instead of `aten._scaled_mm`. The old ops inferred tensor-wise or row-wise scaling from the scale's shape, which cannot express block scaling such as MXFP8. Each scale is now followed by its scaling type and swizzle type, passed as the integer values of `torch.nn.functional.ScalingType` and `torch.nn.functional.SwizzleType` members. The all-gather op takes one `scaling_type_b`/`swizzle_type_b` for all `Bs`. The `result_scales` (all-gather) and `result_scale` (reduce-scatter) arguments are removed; they were applied only to fp8 outputs. Tensor-wise and row-wise results are unchanged. The micro-pipeline tensor-parallel pass in `torch.compile` now leaves a `_scaled_mm` unfused when it has a `scale_result` or a recipe the fused ops do not support, instead of fusing it and failing inside the op.

  Calls with the 2.15 argument list now fail with:
  `RuntimeError: symm_mem::fused_all_gather_scaled_matmul() Expected a value of type 'int' for argument 'scaling_type_a' but instead found type 'list(Tensor)'.`

  Version 2.15:
  ```python
  >>> torch.ops.symm_mem.fused_all_gather_scaled_matmul(
  ...     A_shard, [B], A_scale, [B_scale], gather_dim, group_name,
  ...     biases=[None], result_scales=[None],
  ...     out_dtypes=[torch.bfloat16], use_fast_accum=[False])
  ```

  Version 2.16:
  ```python
  >>> from torch.nn.functional import ScalingType, SwizzleType
  >>> tw, no_swizzle = ScalingType.TensorWise.value, SwizzleType.NO_SWIZZLE.value
  >>> torch.ops.symm_mem.fused_all_gather_scaled_matmul(
  ...     A_shard, [B], A_scale, tw, no_swizzle, [B_scale], tw, no_swizzle,
  ...     gather_dim, group_name,
  ...     biases=[None], out_dtypes=[torch.bfloat16], use_fast_accum=[False])
  ```
  <!-- REVIEW: The ops had no docs in 2.15 and the authors call them private, but `torch.ops.symm_mem.*` is reachable without underscores and 2.16 documents them as experimental; confirm this belongs in bc breaking. Schemas and the error text were checked on CPU with 2.15.0 and the 2.16 RC; a full call needs CUDA GPUs and a process group and was not run. -->
### deprecation
### new features
- Support MXFP8 (`ScalingType.BlockWise1x32` with `float8_e8m0fnu` scales in the `SWIZZLE_32_4_4` layout) in the fused async-TP ops `torch.ops.symm_mem.fused_all_gather_scaled_matmul` and `fused_scaled_matmul_reduce_scatter` on CUDA. Both require gather/scatter dim 0 and per-rank row counts that are multiples of 128 ([#205970](https://github.com/pytorch/pytorch/pull/205970))
- Add `torch.distributed.BackendBase`, a public base class for writing c10d backends in Python, and document how to write, register (including through `torch.distributed.backends` entry points) and test custom backends ([#200689](https://github.com/pytorch/pytorch/pull/200689))
### improvements
- Add `loss_kwarg_mbs` to pipeline schedule `step()` to pass per-microbatch keyword arguments to the loss function, alongside `loss_kwargs`, which every microbatch shares ([#200238](https://github.com/pytorch/pytorch/pull/200238))
- Add `register_post_metadata_inference_cleanup(callback)` to pipeline schedules. It registers a callback that runs after dynamic metadata inference cleans up and returns a `RemovableHandle` ([#199884](https://github.com/pytorch/pytorch/pull/199884))
- Make `torch.distributed.config.compile_on_one_rank` artifacts rank-agnostic: drop the device index from the FX graph cache key so ranks share cache entries, and from `fx_graph_runnable` repro inputs so a repro runs on machines with fewer GPUs ([#196153](https://github.com/pytorch/pytorch/pull/196153), [#196154](https://github.com/pytorch/pytorch/pull/196154))
- Raise a clear error instead of failing inside a Gloo rendezvous when compile-time cross-rank synchronization needs a process group and the default group uses MPI, and read the sync group's timeout from backends that lack backend options, such as UCC ([#204121](https://github.com/pytorch/pytorch/pull/204121))
  <!-- REVIEW: Check whether compile-time cross-rank sync (`get_compile_sync_pg`) is reachable without a private config; 2.15 listed its config as private and not user facing. -->
### bug fixes
- Fix a hang in pipeline schedules on ROCm when pipeline stages share a process group for point-to-point communication: P2P setup now preconnects both directions of each stage pair ([#204061](https://github.com/pytorch/pytorch/pull/204061))
- Fix RNG ops (`rand`, `randn`, `randint`, dropout) failing to compile under `torch.distributed.config.compile_on_one_rank` with `prims::inductor_seed() Expected a value of type 'Device'`. Also fix joint-graph constant folding and pattern replacements, such as the SDPA fusions, silently not firing in that mode ([#196152](https://github.com/pytorch/pytorch/pull/196152), [#201491](https://github.com/pytorch/pytorch/pull/201491))
- Fix pipeline schedules that split input and weight backward (zero bubble, ZBV, and CSV schedules with I/W actions) failing with `RuntimeError: Can't detach views in-place` when a stage output is a view, such as the output of an activation-checkpointed block ([#200199](https://github.com/pytorch/pytorch/pull/200199))
- Fix `DeviceMesh` with eager initialization (a bound `device_id`) creating subgroups in mesh order instead of sorted rank order when `preserve_rank_order=False`, so it now matches lazy initialization. Pass `preserve_rank_order=True` to keep mesh order ([#201949](https://github.com/pytorch/pytorch/pull/201949))
- Fix `init_device_mesh` with eager initialization failing with "its backend does not support splitting" on backends without split support, such as XCCL. It now falls back to `new_group` ([#187891](https://github.com/pytorch/pytorch/pull/187891))
- Fix an intermittent `RuntimeError: Cannot call numel() on tensor with symbolic sizes/strides` when compiling DDP models with `torch.compile`, caused by garbage collection resetting tracing state between submodule compiles ([#199422](https://github.com/pytorch/pytorch/pull/199422))
- Fix Mooncake transfers in the experimental `torch.distributed._transport` API occasionally never completing when Mooncake reused a batch id ([#203623](https://github.com/pytorch/pytorch/pull/203623))
### performance
- Free each pipeline microbatch's loss graph as soon as its backward has run instead of at the end of the schedule, cutting peak memory that grew with the microbatch count ([#199574](https://github.com/pytorch/pytorch/pull/199574))
### docs
- Document that the deprecated `torch.distributed.nn.functional` backward is wrong for non-`SUM` reductions: `all_reduce` with `PRODUCT`, `MAX` or `MIN`, and `reduce` and `reduce_scatter` with any op other than `SUM` ([#200971](https://github.com/pytorch/pytorch/pull/200971))
- List every registered c10d backend in the docs (`nccl-legacy` as the legacy `ProcessGroupNCCL`), correct the NCCL config and third-party backend text, and add missing API docs for `new_subgroups`, `new_subgroups_by_enumeration`, `set_debug_level`, `ProcessGroup`, `DebugLevel`, `DDPCommHookType` and `PostLocalSGDState` ([#200869](https://github.com/pytorch/pytorch/pull/200869))
  <!-- REVIEW: labeled `release notes: distributed (ddp)`, which has no worksheet, but the change is c10d docs; consider moving it to distributed (c10d). -->
- Document the backend contract of the experimental token-switch MoE dispatch API ([#198963](https://github.com/pytorch/pytorch/pull/198963))
  <!-- REVIEW: the change is a docstring contract plus CI tests for the private `torch.distributed._token_switch` module; check whether it merits a docs entry or belongs in not user facing. -->
- Document that tensors from a CUDA symmetric memory pool must not use `record_stream` when allocation decisions must stay identical across ranks ([#203745](https://github.com/pytorch/pytorch/pull/203745))
- Document which NCCL backends read each `TORCH_NCCL_*` environment variable, correct the documented defaults, and add the missing variables (including the `TORCH_FR_*` flight recorder names and `TORCH_WATCHDOG_*`) ([#200870](https://github.com/pytorch/pytorch/pull/200870))
- Document the experimental one-sided window API (`torch.distributed._new_window`, `Window`) ([#201405](https://github.com/pytorch/pytorch/pull/201405))
- Reorganize the `torch.distributed` docs: nest submodule pages under `torch.distributed`, give the one-sided transport docs their own page, and move stray autodoc entries to their sections ([#201077](https://github.com/pytorch/pytorch/pull/201077), [#201160](https://github.com/pytorch/pytorch/pull/201160), [#201182](https://github.com/pytorch/pytorch/pull/201182), [#202108](https://github.com/pytorch/pytorch/pull/202108))
- Document the maturity of the symmetric memory operators, and add reference docs for the fused collective-matmul operators, remote tensor views and previously undocumented Python wrappers ([#200336](https://github.com/pytorch/pytorch/pull/200336))
### devs
- Update the bundled NCCL Extensions (NCCL EP) to v0.2, and turn off `USE_NCCL_EP` when `TORCH_CUDA_ARCH_LIST` has no sm_90 or newer target ([#204741](https://github.com/pytorch/pytorch/pull/204741))
### not user facing
- Skip `TestDistBackend` cases in the parent process before spawning ranks ([#198366](https://github.com/pytorch/pytorch/pull/198366))
- Add hardware-classification labels to distributed tests and make tests and test helpers device-agnostic ([#193329](https://github.com/pytorch/pytorch/pull/193329), [#192695](https://github.com/pytorch/pytorch/pull/192695), [#192418](https://github.com/pytorch/pytorch/pull/192418), [#194849](https://github.com/pytorch/pytorch/pull/194849), [#194578](https://github.com/pytorch/pytorch/pull/194578), [#201548](https://github.com/pytorch/pytorch/pull/201548), [#192424](https://github.com/pytorch/pytorch/pull/192424), [#192712](https://github.com/pytorch/pytorch/pull/192712), [#191905](https://github.com/pytorch/pytorch/pull/191905), [#191419](https://github.com/pytorch/pytorch/pull/191419), [#192945](https://github.com/pytorch/pytorch/pull/192945), [#192764](https://github.com/pytorch/pytorch/pull/192764), [#203126](https://github.com/pytorch/pytorch/pull/203126), [#202776](https://github.com/pytorch/pytorch/pull/202776), [#193702](https://github.com/pytorch/pytorch/pull/193702), [#193502](https://github.com/pytorch/pytorch/pull/193502), [#191094](https://github.com/pytorch/pytorch/pull/191094), [#193326](https://github.com/pytorch/pytorch/pull/193326), [#193123](https://github.com/pytorch/pytorch/pull/193123), [#192585](https://github.com/pytorch/pytorch/pull/192585), [#193138](https://github.com/pytorch/pytorch/pull/193138), [#192442](https://github.com/pytorch/pytorch/pull/192442), [#192046](https://github.com/pytorch/pytorch/pull/192046))
- Port distributed tests to Intel GPUs ([#196635](https://github.com/pytorch/pytorch/pull/196635), [#182784](https://github.com/pytorch/pytorch/pull/182784), [#196898](https://github.com/pytorch/pytorch/pull/196898), [#197338](https://github.com/pytorch/pytorch/pull/197338), [#196522](https://github.com/pytorch/pytorch/pull/196522), [#198063](https://github.com/pytorch/pytorch/pull/198063), [#197181](https://github.com/pytorch/pytorch/pull/197181), [#182906](https://github.com/pytorch/pytorch/pull/182906))
- Re-enable, fix or re-gate distributed and symmetric memory tests on ROCm, including gfx1250 ([#198965](https://github.com/pytorch/pytorch/pull/198965), [#200937](https://github.com/pytorch/pytorch/pull/200937), [#200864](https://github.com/pytorch/pytorch/pull/200864), [#198966](https://github.com/pytorch/pytorch/pull/198966), [#200722](https://github.com/pytorch/pytorch/pull/200722), [#202272](https://github.com/pytorch/pytorch/pull/202272), [#202846](https://github.com/pytorch/pytorch/pull/202846), [#202475](https://github.com/pytorch/pytorch/pull/202475), [#203291](https://github.com/pytorch/pytorch/pull/203291), [#203266](https://github.com/pytorch/pytorch/pull/203266), [#205508](https://github.com/pytorch/pytorch/pull/205508), [#205748](https://github.com/pytorch/pytorch/pull/205748))
- Speed up and stabilize distributed tests (reused workers, shorter delays, peer synchronization, teardown and timeout fixes, tolerance and TF32 adjustments, port reuse, flaky-test fixes, test-harness skip fixes) ([#199769](https://github.com/pytorch/pytorch/pull/199769), [#198273](https://github.com/pytorch/pytorch/pull/198273), [#199513](https://github.com/pytorch/pytorch/pull/199513), [#199826](https://github.com/pytorch/pytorch/pull/199826), [#198130](https://github.com/pytorch/pytorch/pull/198130), [#198157](https://github.com/pytorch/pytorch/pull/198157), [#200033](https://github.com/pytorch/pytorch/pull/200033), [#199796](https://github.com/pytorch/pytorch/pull/199796), [#200682](https://github.com/pytorch/pytorch/pull/200682), [#200695](https://github.com/pytorch/pytorch/pull/200695), [#200371](https://github.com/pytorch/pytorch/pull/200371), [#200373](https://github.com/pytorch/pytorch/pull/200373), [#200374](https://github.com/pytorch/pytorch/pull/200374), [#200927](https://github.com/pytorch/pytorch/pull/200927), [#199116](https://github.com/pytorch/pytorch/pull/199116), [#201254](https://github.com/pytorch/pytorch/pull/201254), [#201423](https://github.com/pytorch/pytorch/pull/201423), [#200875](https://github.com/pytorch/pytorch/pull/200875), [#201952](https://github.com/pytorch/pytorch/pull/201952), [#201852](https://github.com/pytorch/pytorch/pull/201852), [#202354](https://github.com/pytorch/pytorch/pull/202354), [#202352](https://github.com/pytorch/pytorch/pull/202352), [#202799](https://github.com/pytorch/pytorch/pull/202799), [#202896](https://github.com/pytorch/pytorch/pull/202896), [#203985](https://github.com/pytorch/pytorch/pull/203985), [#203514](https://github.com/pytorch/pytorch/pull/203514), [#204272](https://github.com/pytorch/pytorch/pull/204272), [#206465](https://github.com/pytorch/pytorch/pull/206465), [#206481](https://github.com/pytorch/pytorch/pull/206481), [#206412](https://github.com/pytorch/pytorch/pull/206412), [#206305](https://github.com/pytorch/pytorch/pull/206305), [#206666](https://github.com/pytorch/pytorch/pull/206666))
- Keep C++ fake tensors out of code paths that need real tensor data ([#200136](https://github.com/pytorch/pytorch/pull/200136))
- Stop embedding the compile-time autotune block as a docstring in Inductor's Python wrapper module; it remains in the debug log and tlparse output ([#200521](https://github.com/pytorch/pytorch/pull/200521))
- Write torchrun autosummary stubs to the shared docs `generated/` directory ([#201413](https://github.com/pytorch/pytorch/pull/201413))
- Repository tooling: scope related-issue search in issue triage to the repository ([#202961](https://github.com/pytorch/pytorch/pull/202961))
### security
