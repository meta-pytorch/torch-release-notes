
# Release notes worksheet: distributed (torchelastic)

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

## distributed (torchelastic)
### bc breaking
### deprecation
### new features
### improvements
- Make the elastic agent's exit-barrier timeout (previously fixed at 300 s) configurable through `TORCH_ELASTIC_EXIT_BARRIER_TIMEOUT`, `torchrun --exit-barrier-timeout` and `LaunchConfig(exit_barrier_timeout=...)` ([#195543](https://github.com/pytorch/pytorch/pull/195543))
- Assign elastic rendezvous ranks in natural node-address order (`node2` before `node10`) instead of lexicographic order, so rank order follows node order on hosts whose names are not zero-padded ([#194186](https://github.com/pytorch/pytorch/pull/194186))
  <!-- REVIEW: label `release notes: distributed (torchelastic)`; changes rank assignment for mixed-width host names, owner may consider bc breaking -->
### bug fixes
- Fix the elastic agent ignoring the configured `shutdown_timeout`, and falling back to 30 s, when it stops workers after a failure or during a restart ([#192815](https://github.com/pytorch/pytorch/pull/192815))
### performance
### docs
- Nest the `torch.mtia.memory` and `torch.mtia.mtia_graph` API pages under `torch.mtia` in the docs sidebar ([#201403](https://github.com/pytorch/pytorch/pull/201403))
  <!-- REVIEW: this is an MTIA docs change labeled `release notes: distributed (torchelastic)`; there is no MTIA worksheet, so decide whether to publish it here, move it, or drop it as not user facing. -->
- Fix torchrun and elastic docs and docstrings to match current APIs, rewrite the elastic customization guide with runnable examples, and document `TORCHELASTIC_UNINTERRUPTIBLE_STATE_TIMEOUT` ([#200872](https://github.com/pytorch/pytorch/pull/200872))
### devs
### not user facing
### security
