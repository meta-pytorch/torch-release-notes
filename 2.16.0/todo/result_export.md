
# Release notes worksheet: export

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

## export
### bc breaking
- [BE] Remove NNPACK ([#203326](https://github.com/pytorch/pytorch/pull/203326))
- [pytree] Refuse a namedtuple node whose name points to a class that is not a namedtuple ([#205993](https://github.com/pytorch/pytorch/pull/205993))
### deprecation
### new features
### improvements
### bug fixes
- [dynamo][decomp][CPU] Preserve native CPU flash-attention output layout ([#199160](https://github.com/pytorch/pytorch/pull/199160))
- [export] Restore grad mode when a set_grad_enabled region raises ([#202898](https://github.com/pytorch/pytorch/pull/202898))
- [export] Keep no_grad and autocast regions that read a cond's branches or a pytree spec ([#202991](https://github.com/pytorch/pytorch/pull/202991))
- [export] Record fake values for vmap and jvp calls, and keep those calls through dead code elimination ([#202929](https://github.com/pytorch/pytorch/pull/202929))
- [export] Load higher order op regions that return nothing, such as autocast, no_grad and cond ([#202925](https://github.com/pytorch/pytorch/pull/202925))
- [export] Save and load a bool or symbolic result of a custom op next to a tensor ([#205628](https://github.com/pytorch/pytorch/pull/205628))
### performance
### docs
- [export] Document that export does not record an outer autocast ([#205170](https://github.com/pytorch/pytorch/pull/205170))
### devs
### Untopiced
- serialize handles empty output (#198724) ([#198724](https://github.com/pytorch/pytorch/pull/198724))
- Raise user error for joint parameter mutation export ([#186470](https://github.com/pytorch/pytorch/pull/186470))
- [export] Don't rewrite module call signatures from subgraph getitem dedup (#199093) ([#199093](https://github.com/pytorch/pytorch/pull/199093))
- [export] Fix quadratic sympy parsing when deserializing symbolic shapes (#200337) ([#200337](https://github.com/pytorch/pytorch/pull/200337))
- [CPP FakeTensor] Route Fake registrations through Python callbacks ([#190248](https://github.com/pytorch/pytorch/pull/190248))
- Migrate PyTorch and FBGEMM callers to explicit size bounds ([#201149](https://github.com/pytorch/pytorch/pull/201149))
- [export] Recompile once when inlining no_grad and autocast regions ([#204723](https://github.com/pytorch/pytorch/pull/204723))
- [export][serde] Serialize SymBoolArgument in graph input/output specs (#187391) ([#187391](https://github.com/pytorch/pytorch/pull/187391))
### not user facing
### security
