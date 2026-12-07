
# Release notes worksheet: distributed (c10d)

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

## distributed (c10d)
### bc breaking
- [c10d] Move FakeProcessGroup from C++ to a Python PyBackend ([#202141](https://github.com/pytorch/pytorch/pull/202141))
- [c10d] Remove CompletionHook; FlightRecorderHook uses result futures ([#203328](https://github.com/pytorch/pytorch/pull/203328))
### deprecation
- [c10d] Remove legacy TCPStore backend; use_libuv=False is a no-op ([#204261](https://github.com/pytorch/pytorch/pull/204261))
### new features
### improvements
### bug fixes
- Add py::detail::is_new_style_constructor() to the TCPStore.__init__ wrapper ([#205863](https://github.com/pytorch/pytorch/pull/205863))
### performance
### docs
### devs
### Untopiced
### not user facing
- [distributed] Fix duplicate test class collection; shorten RPC CUDA model delay ([#199865](https://github.com/pytorch/pytorch/pull/199865))
- [c10d] Use dist.get_backend_impl to abort in shrink tests ([#200372](https://github.com/pytorch/pytorch/pull/200372))
- [xpu][test] Port test/distributed/test_c10d_nccl.py distributed tests cases on Intel GPUs ([#197182](https://github.com/pytorch/pytorch/pull/197182))
### security
