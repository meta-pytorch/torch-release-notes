
# Release notes worksheet: aotdispatcher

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

## aotdispatcher
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Fix `torch.cond` accepting a branch output that aliases an input when the branch mutates an operand; it now raises the usual aliasing error ([#201809](https://github.com/pytorch/pytorch/pull/201809))
- Fix min-cut partitioner failures with `compile_on_one_rank`, activation memory budgets, selective checkpointing, and checkpointed code that simplifies away ([#200822](https://github.com/pytorch/pytorch/pull/200822), [#201245](https://github.com/pytorch/pytorch/pull/201245), [#199629](https://github.com/pytorch/pytorch/pull/199629))
- Fix joint tracing and cache misses for nested `torch.compiler.nested_compile_region` subgraphs ([#192841](https://github.com/pytorch/pytorch/pull/192841), [#192842](https://github.com/pytorch/pytorch/pull/192842))
- Fix `misaligned address` crashes in training graphs with effectful ops ([#201731](https://github.com/pytorch/pytorch/pull/201731))
- Fix loaded compiled artifacts packing saved tensors twice under inlined saved tensors hooks ([#200551](https://github.com/pytorch/pytorch/pull/200551))
### performance
- Reduce per-call overhead of compiled functions whose inputs require grad ([#199186](https://github.com/pytorch/pytorch/pull/199186), [#199187](https://github.com/pytorch/pytorch/pull/199187), [#199408](https://github.com/pytorch/pytorch/pull/199408))
### docs
### devs
### not user facing
### security
