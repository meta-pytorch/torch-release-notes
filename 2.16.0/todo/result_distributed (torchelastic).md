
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## distributed (torchelastic)
### bc breaking
### deprecation
### new features
### improvements
- Make the elastic agent's exit-barrier timeout configurable (`--exit-barrier-timeout`) ([#195543](https://github.com/pytorch/pytorch/pull/195543))
- Assign rendezvous ranks in natural host order (`node2` before `node10`) ([#194186](https://github.com/pytorch/pytorch/pull/194186))
  <!-- REVIEW: changes rank assignment; consider bc breaking. -->
### bug fixes
- Fix the elastic agent ignoring `shutdown_timeout` when stopping workers ([#192815](https://github.com/pytorch/pytorch/pull/192815))
### performance
### docs
- Fix torchrun and elastic docs and rewrite the customization guide ([#200872](https://github.com/pytorch/pytorch/pull/200872))
### devs
### not user facing
### security
