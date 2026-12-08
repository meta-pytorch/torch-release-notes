
# Release notes worksheet: optim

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

## optim
### bc breaking
- Optimizers and learning rate schedulers now raise `ValueError` for out-of-range hyperparameters ([#206075](https://github.com/pytorch/pytorch/pull/206075), [#206070](https://github.com/pytorch/pytorch/pull/206070), [#199953](https://github.com/pytorch/pytorch/pull/199953))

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
### deprecation
- `Optimizer.load_state_dict` will stop casting optimizer state to the parameter dtype ([#201779](https://github.com/pytorch/pytorch/pull/201779))

  A future release will keep the saved dtype of state such as `exp_avg`. Now `load_state_dict` emits `FutureWarning: Optimizer.load_state_dict currently casts non-step state tensors to the parameter dtype ...` when they differ. Use `torch.optim.preserve_state_dtype_on_load()` to opt in now, or `preserve_state_dtype_on_load(False)` to keep casting without the warning.

  Version 2.15:
  ```python
  # assuming param dtype is bf16
  opt.load_state_dict(sd)  # fp32 state cast to bf16
  ```

  Version 2.16:
  ```python
  opt.load_state_dict(sd)  # same, plus FutureWarning
  with torch.optim.preserve_state_dtype_on_load():
      opt.load_state_dict(sd)  # state stays fp32
  ```
### new features
### improvements
- Add a meta kernel for fused `AdamW` with a tensor `lr`, avoiding OOMs during DTensor sharding propagation ([#200362](https://github.com/pytorch/pytorch/pull/200362))
### bug fixes
- `swa_utils.update_bn` now resets every submodule to its own training mode (not the root module's training mode) ([#205939](https://github.com/pytorch/pytorch/pull/205939))
### performance
- Speed up foreach `Rprop` by computing gradient signs with horizontally fused `torch._foreach_sign` vs per-tensor `sign` ([#206058](https://github.com/pytorch/pytorch/pull/206058))
### docs
### devs
### not user facing
### security
