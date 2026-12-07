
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## foreach_frontend
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Support unsigned integer dtypes (`uint16`, `uint32`, `uint64`) in `torch._foreach_copy_` on CUDA, which raised `NotImplementedError` and broke, for example, passing a stateless RNG key to a function compiled with `mode="reduce-overhead"` ([#199172](https://github.com/pytorch/pytorch/pull/199172))
- Fix a segfault in `torch._foreach_copy` when its two lists have different lengths, and an out-of-bounds read when a `__torch_dispatch__` mode returns more or fewer values than the op's schema declares; both now raise an error ([#196085](https://github.com/pytorch/pytorch/pull/196085))
- Fix in-place foreach ops on complex inputs under `torch.compile` ([#201839](https://github.com/pytorch/pytorch/pull/201839))
- Fix Inductor's reinplacing pass analyzing later candidates with stale aliasing and layout metadata ([#205353](https://github.com/pytorch/pytorch/pull/205353))
- Cap the number of dynamic-shape sub-kernels per combo kernel, fixing `RecursionError` and very long compiles for large dynamic `torch.cat` ([#205934](https://github.com/pytorch/pytorch/pull/205934))
### performance
- Add fused CUDA kernels for `_foreach_add` and `_foreach_sub`, in-place and out-of-place, when one list is `float32` and the other is `float16` or `bfloat16` (for example `float32` parameters updated from `bfloat16` buffers); these previously launched one kernel per tensor ([#203910](https://github.com/pytorch/pytorch/pull/203910), [#205360](https://github.com/pytorch/pytorch/pull/205360))
  <!-- REVIEW: #205360 narrowed #203910's dtype pairs to those involving float32 and added an out-of-place float32-output path; check the stated coverage. -->
### docs
### devs
### not user facing
- Collect existing Inductor and AOTInductor test skip conditions at test collection time ([#203629](https://github.com/pytorch/pytorch/pull/203629))
- Enable more `test_foreach.py` cases on XPU ([#202763](https://github.com/pytorch/pytorch/pull/202763))
- Expose existing test skip conditions at collection time so skipped tests can be pruned before sharding ([#203627](https://github.com/pytorch/pytorch/pull/203627))
### security
