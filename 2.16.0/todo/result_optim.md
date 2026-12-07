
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## optim
### bc breaking
- Optimizers and learning rate schedulers now reject out-of-range hyperparameters at construction with a `ValueError` ([#206075](https://github.com/pytorch/pytorch/pull/206075), [#206070](https://github.com/pytorch/pytorch/pull/206070))

  Several hyperparameters that were previously accepted, and could silently produce wrong or NaN learning rates, now raise:
  - `StepLR`: `step_size` must be a positive `int`. Floats such as `2.0` and values `<= 0` raise `Expected positive integer step_size, but got ...`.
  - `ConstantLR`: `factor` must be in `[0, 1]`; NaN now raises. With `factor=0`, reaching `total_iters` raises `ValueError: undoing multiplying by a factor of 0 is undefined` instead of `ZeroDivisionError`.
  - `LinearLR`: a NaN `start_factor` or `end_factor` raises.
  - `RMSprop`: `alpha` must be in `[0, 1]` (`Invalid alpha value: ...`).
  - `Rprop`: `step_sizes` must satisfy `0 <= min <= max` (`Invalid step size values: ...`).
  - `SGD`: `dampening` must be in `[0, 1]` (`Invalid dampening value: ...`).
  - `swa_utils.get_ema_avg_fn` and `get_ema_multi_avg_fn`: a NaN `decay` raises.

  To migrate, pass values in the documented ranges; for `StepLR`, convert a computed step size with `int(...)`.

  Version 2.15:
  ```python
  >>> opt = torch.optim.SGD([torch.nn.Parameter(torch.ones(2))], lr=1.0)
  >>> torch.optim.lr_scheduler.StepLR(opt, step_size=2.0)
  <torch.optim.lr_scheduler.StepLR object at 0x...>
  >>> torch.optim.RMSprop([torch.nn.Parameter(torch.ones(2))], alpha=1.5)
  RMSprop (...)
  ```

  Version 2.16:
  ```python
  >>> torch.optim.lr_scheduler.StepLR(opt, step_size=2.0)
  ValueError: Expected positive integer step_size, but got 2.0
  >>> torch.optim.lr_scheduler.StepLR(opt, step_size=int(2.0))
  <torch.optim.lr_scheduler.StepLR object at 0x...>
  >>> torch.optim.RMSprop([torch.nn.Parameter(torch.ones(2))], alpha=1.5)
  ValueError: Invalid alpha value: 1.5
  ```
  <!-- REVIEW: placed in bc breaking because StepLR(step_size=2.0) worked correctly in 2.15 and now raises; the other checks mostly reject values that already misbehaved, so the owner may prefer to split them into bug fixes. -->
### deprecation
- `Optimizer.load_state_dict` will stop casting optimizer state to the parameter dtype; add `torch.optim.preserve_state_dtype_on_load` to choose the behavior now ([#201779](https://github.com/pytorch/pytorch/pull/201779))

  `Optimizer.load_state_dict` casts non-step floating-point state tensors (such as momentum buffers or Adam's `exp_avg`) to the parameter dtype. In a future release it will keep the dtype saved in the checkpoint and only move the tensors to the parameter's device. When a loaded state tensor's dtype differs from its parameter's, `load_state_dict` now emits a `FutureWarning`. Wrap the call in `with torch.optim.preserve_state_dtype_on_load():` to opt in to the new behavior now, if your optimizer implementation supports the saved state dtypes, or in `with torch.optim.preserve_state_dtype_on_load(False):` to keep the current behavior and silence the warning. The handling of `step` tensors is unchanged. `ZeroRedundancyOptimizer` keeps the current behavior without warning.

  Version 2.15:
  ```python
  >>> p32 = torch.nn.Parameter(torch.ones(2))
  >>> opt = torch.optim.SGD([p32], lr=0.1, momentum=0.9)
  >>> opt.state[p32] = {"momentum_buffer": torch.full((2,), 0.5)}
  >>> sd = opt.state_dict()
  >>> p16 = torch.nn.Parameter(torch.ones(2, dtype=torch.bfloat16))
  >>> opt2 = torch.optim.SGD([p16], lr=0.1, momentum=0.9)
  >>> opt2.load_state_dict(sd)
  >>> opt2.state[p16]["momentum_buffer"].dtype
  torch.bfloat16
  ```

  Version 2.16:
  ```python
  >>> opt2.load_state_dict(sd)
  FutureWarning: Optimizer.load_state_dict currently casts non-step state tensors to the parameter dtype for floating-point parameters. In a future release, the default will preserve their saved dtype. Use torch.optim.preserve_state_dtype_on_load() to opt in if the saved state dtypes are supported by your optimizer implementation, or torch.optim.preserve_state_dtype_on_load(False) to keep the current behavior and silence this warning. The step tensor policy is unchanged.
  >>> opt2.state[p16]["momentum_buffer"].dtype
  torch.bfloat16
  >>> with torch.optim.preserve_state_dtype_on_load():  # opt in to the future default
  ...     opt2.load_state_dict(sd)
  >>> opt2.state[p16]["momentum_buffer"].dtype
  torch.float32
  >>> with torch.optim.preserve_state_dtype_on_load(False):  # keep casting, no warning
  ...     opt2.load_state_dict(sd)
  ```
### new features
### improvements
- Add a Meta kernel for fused AdamW with a tensor learning rate, so DTensor/FSDP2 sharding propagation no longer allocates real GPU tensors (which could OOM) when the learning rate is a tensor ([#200362](https://github.com/pytorch/pytorch/pull/200362))
### bug fixes
- Raise a `ValueError` in `SGD` for NaN `lr`, `momentum` or `weight_decay` instead of silently producing NaN parameters, matching the other built-in optimizers ([#199953](https://github.com/pytorch/pytorch/pull/199953))
- Fix `torch.optim.swa_utils.update_bn` resetting every submodule to the root module's training mode; each submodule's own mode is now restored ([#205939](https://github.com/pytorch/pytorch/pull/205939))
### performance
- Compute gradient signs for a whole parameter group at once in the foreach implementation of `Rprop` ([#206058](https://github.com/pytorch/pytorch/pull/206058))
### docs
### devs
### not user facing
### security
