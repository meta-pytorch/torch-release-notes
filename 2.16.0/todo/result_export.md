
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## export
### bc breaking
- Loading a pytree `TreeSpec` now raises `TypeError` when a namedtuple node's saved name resolves to a non-namedtuple class ([#205993](https://github.com/pytorch/pytorch/pull/205993))

  This hits saved exported programs and AOTInductor packages whose spec names an edited or re-registered class, which 2.15 loaded wrongly. Regenerate the artifact or register the original class with `torch.utils._pytree._register_namedtuple(cls, serialized_type_name=...)`.

  Version 2.15:
  ```python
  >>> node = {"type": "collections.namedtuple", "context": "builtins.tuple", "children_spec": []}
  >>> pytree.treespec_loads(json.dumps([1, node]))
  TreeSpec(namedtuple, <class 'tuple'>, [])
  ```

  Version 2.16:
  ```python
  >>> pytree.treespec_loads(json.dumps([1, node]))
  TypeError: Can't deserialize TreeSpec of namedtuple class builtins.tuple: ... not a namedtuple class.
  ```
### deprecation
### new features
### improvements
### bug fixes
- Fix exported `no_grad` and `autocast` regions: grad mode leaking after an exception, dropped `no_grad` around `torch.cond`, and `SpecViolationError` on save or load ([#202898](https://github.com/pytorch/pytorch/pull/202898), [#202991](https://github.com/pytorch/pytorch/pull/202991), [#202925](https://github.com/pytorch/pytorch/pull/202925))
- Fix `torch.export.save` and `load` for `SymBool` inputs and outputs, empty outputs, and custom ops returning a tensor plus a bool or `SymInt` ([#187391](https://github.com/pytorch/pytorch/pull/187391), [#198724](https://github.com/pytorch/pytorch/pull/198724), [#205628](https://github.com/pytorch/pytorch/pull/205628))
- Fix exported programs that use `torch.vmap` or `torch.func.jvp` ([#202929](https://github.com/pytorch/pytorch/pull/202929))
- Fix `torch.export.unflatten` raising `AttributeError` after subgraph deduplication ([#199093](https://github.com/pytorch/pytorch/pull/199093))
- Fix `run_decompositions` removing global fake-tensor rules ([#184052](https://github.com/pytorch/pytorch/pull/184052))
- Fix `torch.export` and `torch.compile` pinning inherited fp32 precision settings ([#201843](https://github.com/pytorch/pytorch/pull/201843))
- Fix export of `torch.autocast` blocks in strict mode and inside `torch.cond` when only the autocast makes input dtypes match ([#205172](https://github.com/pytorch/pytorch/pull/205172))
### performance
- Speed up `torch.export.export` with many `no_grad` or `autocast` blocks, and `torch.export.load` with many symbolic shapes ([#204723](https://github.com/pytorch/pytorch/pull/204723), [#200337](https://github.com/pytorch/pytorch/pull/200337))
### docs
- Document keeping a `torch.autocast` entered outside the exported module ([#205170](https://github.com/pytorch/pytorch/pull/205170))
### devs
### not user facing
- Raise a clear `RuntimeError` instead of internal assertions when a joint forward/backward export mutates a module parameter; only private entry points reach this ([#186470](https://github.com/pytorch/pytorch/pull/186470))
- Route fake tensor registrations through Python callbacks for the experimental C++ fake tensor ([#190248](https://github.com/pytorch/pytorch/pull/190248))
- Replace deprecated `_check_is_size` calls with explicit non-negative checks in export patches and Inductor tests ([#201149](https://github.com/pytorch/pytorch/pull/201149))
- Narrow fake mode lookups to a Python `FakeTensorMode` where callers need one ([#204151](https://github.com/pytorch/pytorch/pull/204151))
- Pickle C++ fake tensors by metadata in the Dynamo, Inductor and export picklers ([#200130](https://github.com/pytorch/pytorch/pull/200130))
- Route Triton-only pass sites through a user-kernel higher-order-op registry so other kernel DSLs can plug in ([#202442](https://github.com/pytorch/pytorch/pull/202442))
- Add fake tensor accessor helpers that handle both Python and C++ fake tensors ([#193750](https://github.com/pytorch/pytorch/pull/193750))
- Track C++ fake tensors in non-strict export leak detection ([#200134](https://github.com/pytorch/pytorch/pull/200134))
### security
