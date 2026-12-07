
# Release notes worksheet: distributed (sharded)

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

## distributed (sharded)
### bc breaking
- `ShardedGradScaler` now defaults to the current accelerator instead of CUDA ([#200621](https://github.com/pytorch/pytorch/pull/200621))

  The default value of `device` changes from `"cuda"` to `None`, which resolves to `torch.accelerator.current_accelerator()`, falling back to `"cuda"` when there is none. Before, on non-CUDA accelerators (XPU, HPU, MTIA, PrivateUse1 backends), a default-constructed `ShardedGradScaler` warned `torch.cuda.amp.GradScaler is enabled, but CUDA is not available.  Disabling.` and FSDP mixed-precision training ran without loss scaling. It is now enabled on that accelerator. CUDA machines, CPU-only machines and MPS (which detection skips) are unchanged. CPU training on a host with an accelerator (for example with Gloo) now enables the scaler on the accelerator, and the `found_inf` all-reduce in `unscale_()` then fails; pass `device="cpu"` for CPU training. A PrivateUse1 backend that registers accelerator hooks without a matching Python device module now raises `RuntimeError` at construction. Pass `device="cuda"` to restore the old behavior.

  Version 2.15:
  ```python
  # On a machine whose accelerator is XPU
  >>> scaler = ShardedGradScaler()
  UserWarning: torch.cuda.amp.GradScaler is enabled, but CUDA is not available.  Disabling.
  >>> scaler.is_enabled()
  False
  ```

  Version 2.16:
  ```python
  # On a machine whose accelerator is XPU
  >>> scaler = ShardedGradScaler()
  >>> scaler.is_enabled()
  True
  >>> ShardedGradScaler(device="cuda").is_enabled()  # old behavior
  UserWarning: torch.cuda.amp.GradScaler is enabled, but CUDA is not available.  Disabling.
  False
  ```
  <!-- REVIEW: run on a CPU-only build with torch.accelerator.current_accelerator() mocked to return xpu; confirm on real XPU hardware. -->
### deprecation
### new features
### improvements
### bug fixes
- Fix `ShardedGradScaler` failing to back off the scale with CPU-offloaded gradients, caused by a non-blocking device-to-host copy of `found_inf` ([#203513](https://github.com/pytorch/pytorch/pull/203513))
  <!-- REVIEW: label `release notes: distributed (sharded)`; FSDP code, owner may prefer distributed (fsdp) -->
### performance
### docs
- Add examples to the `reduce_scatter` docstring and fix misleading comments in distributed docstring examples ([#190935](https://github.com/pytorch/pytorch/pull/190935))
  <!-- REVIEW: label `release notes: distributed (sharded)`; the docstring is in c10d, so the owner may prefer distributed (c10d) -->
### devs
### not user facing
- Fix a ShardedTensor test deadlock by shutting down RPC before the NCCL barrier ([#200369](https://github.com/pytorch/pytorch/pull/200369))
- Make ShardedTensor test placements device-agnostic ([#193531](https://github.com/pytorch/pytorch/pull/193531))
### security
