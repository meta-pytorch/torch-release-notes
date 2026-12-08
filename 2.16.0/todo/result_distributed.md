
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## distributed
### bc breaking
- `torch.ops.symm_mem.fused_all_gather_scaled_matmul` and `fused_scaled_matmul_reduce_scatter` now take a scaling type and swizzle type after each scale, and drop `result_scales`/`result_scale` ([#205965](https://github.com/pytorch/pytorch/pull/205965), [#205967](https://github.com/pytorch/pytorch/pull/205967))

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
### deprecation
### new features
- Support MXFP8 block scaling in the fused async-TP ops `fused_all_gather_scaled_matmul` and `fused_scaled_matmul_reduce_scatter` ([#205970](https://github.com/pytorch/pytorch/pull/205970))
- Add `torch.distributed.BackendBase` for writing c10d backends in Python, and document custom backends ([#200689](https://github.com/pytorch/pytorch/pull/200689))
### improvements
- Add `loss_kwarg_mbs` (per-microbatch loss kwargs) to pipeline `step()`, and `register_post_metadata_inference_cleanup()` ([#200238](https://github.com/pytorch/pytorch/pull/200238), [#199884](https://github.com/pytorch/pytorch/pull/199884))
- Share FX graph cache entries and `fx_graph_runnable` repros across ranks under `compile_on_one_rank` ([#196153](https://github.com/pytorch/pytorch/pull/196153), [#196154](https://github.com/pytorch/pytorch/pull/196154))
### bug fixes
- Fix pipeline hangs on ROCm with a shared P2P group, and `Can't detach views in-place` in split-backward schedules ([#204061](https://github.com/pytorch/pytorch/pull/204061), [#200199](https://github.com/pytorch/pytorch/pull/200199))
- Fix RNG op compile failures and skipped joint-graph pattern passes under `compile_on_one_rank` ([#196152](https://github.com/pytorch/pytorch/pull/196152), [#201491](https://github.com/pytorch/pytorch/pull/201491))
- Fix eager `DeviceMesh` subgroup rank order, and eager `init_device_mesh` on backends without split support such as XCCL ([#201949](https://github.com/pytorch/pytorch/pull/201949), [#187891](https://github.com/pytorch/pytorch/pull/187891))
- Fix intermittent `Cannot call numel() on tensor with symbolic sizes/strides` compiling DDP ([#199422](https://github.com/pytorch/pytorch/pull/199422))
- Fix Mooncake transfers in `torch.distributed._transport` sometimes never completing ([#203623](https://github.com/pytorch/pytorch/pull/203623))
### performance
- Free each pipeline microbatch's loss graph after its backward to lower peak memory ([#199574](https://github.com/pytorch/pytorch/pull/199574))
### docs
- Document all c10d backends, `TORCH_NCCL_*` variables, the window API and missing APIs; reorganize the distributed docs ([#200869](https://github.com/pytorch/pytorch/pull/200869), [#200870](https://github.com/pytorch/pytorch/pull/200870), [#201405](https://github.com/pytorch/pytorch/pull/201405), [#201077](https://github.com/pytorch/pytorch/pull/201077), [#201160](https://github.com/pytorch/pytorch/pull/201160), [#201182](https://github.com/pytorch/pytorch/pull/201182), [#202108](https://github.com/pytorch/pytorch/pull/202108))
- Document symmetric memory op maturity and `record_stream` limits, and the token-switch backend contract ([#200336](https://github.com/pytorch/pytorch/pull/200336), [#203745](https://github.com/pytorch/pytorch/pull/203745), [#198963](https://github.com/pytorch/pytorch/pull/198963))
- Move the `torch.distributed` submodule pages (`distributed.tensor`, FSDP, RPC, elastic and others) under `distributed/` in the docs; the old URLs redirect but drop their `#anchors` ([#200857](https://github.com/pytorch/pytorch/pull/200857))
### devs
- Update bundled NCCL EP to v0.2; disable `USE_NCCL_EP` without an sm_90+ target ([#204741](https://github.com/pytorch/pytorch/pull/204741))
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
- Report a clear error for the private compile-time cross-rank sync group under an MPI default group, and read its timeout from backends such as UCC ([#204121](https://github.com/pytorch/pytorch/pull/204121))
### security
