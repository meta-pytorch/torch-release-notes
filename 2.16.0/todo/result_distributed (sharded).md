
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## distributed (sharded)
### bc breaking
- `ShardedGradScaler` now defaults to the current accelerator instead of CUDA ([#200621](https://github.com/pytorch/pytorch/pull/200621))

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
### deprecation
### new features
### improvements
### bug fixes
- Fix `ShardedGradScaler` not backing off the scale with CPU-offloaded gradients ([#203513](https://github.com/pytorch/pytorch/pull/203513))
### performance
### docs
### devs
### not user facing
- Fix a ShardedTensor test deadlock by shutting down RPC before the NCCL barrier ([#200369](https://github.com/pytorch/pytorch/pull/200369))
- Make ShardedTensor test placements device-agnostic ([#193531](https://github.com/pytorch/pytorch/pull/193531))
### security
