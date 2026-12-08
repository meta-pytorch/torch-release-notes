
# Release notes worksheet: distributed (rpc)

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

## distributed (rpc)
### bc breaking
### deprecation
- Deprecate `torch.distributed.rpc` ([#203464](https://github.com/pytorch/pytorch/pull/203464))

  `init_rpc` now warns `FutureWarning: torch.distributed.rpc is deprecated since 2.16`. Use Monarch, Ray or gRPC instead; RRef, distributed autograd and `DistributedOptimizer` have no replacement.

  Version 2.15:
  ```python
  rpc.init_rpc("w0", rank=0, world_size=1)
  ```

  Version 2.16:
  ```python
  rpc.init_rpc("w0", rank=0, world_size=1)  # FutureWarning
  ```
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### not user facing
- Mark unused parameters in distributed RPC and autograd C++ code ([#199463](https://github.com/pytorch/pytorch/pull/199463))
### security
