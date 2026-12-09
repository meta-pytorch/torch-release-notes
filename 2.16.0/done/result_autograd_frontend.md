
# Release notes worksheet: autograd_frontend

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

## autograd_frontend
### bc breaking
- Selective activation checkpointing (SAC) under a `saved_tensors_hooks` context such as `save_on_cpu` now raises unless `torch.utils.checkpoint.checkpoint` passes `respect_saved_tensors_hooks` explicitly ([#200627](https://github.com/pytorch/pytorch/pull/200627))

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
### deprecation
### new features
- Add `disallow_implicit_grad_accumulation=True` to `Tensor.backward`, `torch.autograd.backward` and `torch.autograd.grad` to raise if the autograd engine would implicitly sum gradients due to a tensor being used multiple times during the forward ([#203413](https://github.com/pytorch/pytorch/pull/203413))
### improvements
- Accept any `Mapping` of tensors, such as a `state_dict`, as `inputs` to `torch.autograd.grad` and `backward` ([#178500](https://github.com/pytorch/pytorch/pull/178500))
- Make `torch.utils.checkpoint` device-agnostic, so `privateuse1` backends work without patching it ([#196951](https://github.com/pytorch/pytorch/pull/196951))
### bug fixes
### performance
- Speed up `mean` backward and cut its memory use; its gradient is now an expanded view, as with `sum` ([#202976](https://github.com/pytorch/pytorch/pull/202976))
- Reduce the overhead of autograd thread-local state ([#201876](https://github.com/pytorch/pytorch/pull/201876))
### docs
### devs
### not user facing
### security
