
# Release notes worksheet: accelerator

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

## accelerator
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Fix `torch.amp.GradScaler()` disabling itself on XPU and MPS; it now defaults to the current accelerator ([#196195](https://github.com/pytorch/pytorch/pull/196195))
  <!-- REVIEW: bc breaking, as for ShardedGradScaler? -->
- Fix `torch.Stream` contexts not switching the current device ([#203167](https://github.com/pytorch/pytorch/pull/203167))
- Honor the `blocking` argument of `torch.Event`, which was accepted but ignored; C++ `c10::EventFlag` values are now combinable bit flags, such as `EventFlag::TIMING | EventFlag::BLOCKING` ([#189017](https://github.com/pytorch/pytorch/pull/189017))
### performance
### docs
- Move the `torch.mtia.memory` and `torch.mtia.mtia_graph` doc pages under `torch.mtia` in the docs sidebar ([#201403](https://github.com/pytorch/pytorch/pull/201403))
### devs
- Let out-of-tree backends implement IPC events in `c10::Event`, configure `@modules` tests, and skip tests with `PYTORCH_TEST_EXCLUDE_HW_CLASSIFICATION`; add a guide to reusing PyTorch's tests for these backends ([#193111](https://github.com/pytorch/pytorch/pull/193111), [#189387](https://github.com/pytorch/pytorch/pull/189387), [#203694](https://github.com/pytorch/pytorch/pull/203694), [#189376](https://github.com/pytorch/pytorch/pull/189376))
### not user facing
### security
