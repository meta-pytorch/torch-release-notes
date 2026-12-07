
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
### deprecation
- Add Optimizer.preserve_state_dtype_on_load context manager ([#201779](https://github.com/pytorch/pytorch/pull/201779))
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
- Reject NaN lr, momentum and weight_decay in SGD ([#199953](https://github.com/pytorch/pytorch/pull/199953))
- Batch gradient sign calculation in foreach Rprop ([#206058](https://github.com/pytorch/pytorch/pull/206058))
- [optim] Validate optimizer and scheduler hyperparameters ([#206075](https://github.com/pytorch/pytorch/pull/206075))
- [optim] Validate SGD dampening range ([#206070](https://github.com/pytorch/pytorch/pull/206070))
- Restore submodule training modes in swa_utils.update_bn ([#205939](https://github.com/pytorch/pytorch/pull/205939))
### not user facing
### security
