
# Release notes worksheet: foreach_frontend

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

## foreach_frontend
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Support unsigned integer dtypes in CUDA `_foreach_copy_`, and fix a segfault in `_foreach_copy` with mismatched list lengths and in-place foreach ops on complex inputs under `torch.compile` ([#199172](https://github.com/pytorch/pytorch/pull/199172), [#196085](https://github.com/pytorch/pytorch/pull/196085), [#201839](https://github.com/pytorch/pytorch/pull/201839))
### performance
- Enable the foreach fast path on CUDA `_foreach_add` and `_foreach_sub` for `float32` lists mixed with `float16` or `bfloat16` lists ([#203910](https://github.com/pytorch/pytorch/pull/203910), [#205360](https://github.com/pytorch/pytorch/pull/205360))
### docs
### devs
### not user facing
- Collect existing Inductor and AOTInductor test skip conditions at test collection time ([#203629](https://github.com/pytorch/pytorch/pull/203629))
- Enable more `test_foreach.py` cases on XPU ([#202763](https://github.com/pytorch/pytorch/pull/202763))
- Expose existing test skip conditions at collection time so skipped tests can be pruned before sharding ([#203627](https://github.com/pytorch/pytorch/pull/203627))
### security
