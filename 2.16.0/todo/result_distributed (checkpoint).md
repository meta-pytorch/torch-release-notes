
# Release notes worksheet: distributed (checkpoint)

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

## distributed (checkpoint)
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
### not user facing
- Port 4 tests under test/distributed folder to XPU ([#195612](https://github.com/pytorch/pytorch/pull/195612))
- [xpu][test] Port distributed _shard tests cases on Intel GPUs ([#195952](https://github.com/pytorch/pytorch/pull/195952))
- [distributed] Reuse worker processes in DTensor, checkpoint state_dict and ZeRO tests ([#199539](https://github.com/pytorch/pytorch/pull/199539))
- [DCP][bugfix] Use _has_storage_data to detect wrapper subclasses in state dict staging ([#204440](https://github.com/pytorch/pytorch/pull/204440))
- [Testcase Refactoring] Tag test_planner.py DCP test classes with hw_classification ([#193525](https://github.com/pytorch/pytorch/pull/193525))
- [Testcase Refactoring] Migrate test_async_process_executor.py to capability-based gating ([#193100](https://github.com/pytorch/pytorch/pull/193100))
### security
