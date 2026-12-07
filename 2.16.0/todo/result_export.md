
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
- Loading a pytree `TreeSpec` now raises `TypeError` when a namedtuple node's saved name points to a class that is not a namedtuple ([#205993](https://github.com/pytorch/pytorch/pull/205993))

  A saved treespec, such as the input and output specs inside a `torch.export.save` file or an AOTInductor package, stores each namedtuple node by its class's serialized name. On load, that name can point to a different class, for example when the file was edited or the class registered under that name changed. Loading accepted whatever class it found: a dataclass under that name was built in place of the namedtuple, `builtins.tuple` or `torch.Size` failed later or built a wrong value, and a spec that was stored but never unflattened (for example a submodule signature kept with `preserve_module_call_signature`) loaded fine. Now the whole load fails. For a user class, the error says that another class may share the name and that each class then needs its own `serialized_type_name`. Otherwise, regenerate the artifact with the current class. To load it as is, register the original namedtuple class with `torch.utils._pytree._register_namedtuple(cls, serialized_type_name=...)`, which replaces the current class under that name.

  Version 2.15:
  ```python
  >>> import json
  >>> import torch.utils._pytree as pytree
  >>> node = {"type": "collections.namedtuple", "context": "builtins.tuple", "children_spec": []}
  >>> pytree.treespec_loads(json.dumps([1, node]))
  TreeSpec(namedtuple, <class 'tuple'>, [])
  ```

  Version 2.16:
  ```python
  >>> pytree.treespec_loads(json.dumps([1, node]))
  TypeError: Can't deserialize TreeSpec of namedtuple class builtins.tuple: the name points to <class 'tuple'>, which is not a namedtuple class. The spec was edited or is corrupt.
  ```
### deprecation
### new features
### improvements
### bug fixes
- Fix grad mode staying off (or on) after an exported program raises inside a `torch.no_grad()` (or `torch.enable_grad()`) block, including through `torch.export.unflatten` and after `torch.export.load` ([#202898](https://github.com/pytorch/pytorch/pull/202898))
- Fix export dropping a `torch.no_grad()` block that calls `torch.cond`, so the exported program computed gradients that eager did not; also fix such `autocast` blocks breaking `torch.export.save`, and `no_grad` blocks that read a pytree spec failing with `SpecViolationError: Node.meta ... is missing val field` ([#202991](https://github.com/pytorch/pytorch/pull/202991))
- Fix exported programs that use `torch.vmap` or `torch.func.jvp`: `graph.eliminate_dead_code()` no longer removes required functorch calls, passes no longer raise `Cannot access storage of BatchedTensorImpl`, and exporting `jvp` inside `vmap` no longer fails with `AttributeError` ([#202929](https://github.com/pytorch/pytorch/pull/202929))
- Fix `torch.export.load` failing with `SpecViolationError: Node.meta wrap_with_set_grad_enabled is missing val field` on programs with an `autocast`, `no_grad` or `cond` region that returns nothing, such as a buffer update under `no_grad` ([#202925](https://github.com/pytorch/pytorch/pull/202925))
- Fix `torch.export.load` failing on custom ops that return `(Tensor, bool)`, and `torch.export.save` failing with `Unhandled output type` on custom ops that return a tensor plus a `SymInt`, `SymBool` or `Scalar` under dynamic shapes ([#205628](https://github.com/pytorch/pytorch/pull/205628))
- Fix `torch.export.save` raising `AssertionError: TODO` for programs with a `SymBool` input or output (such as returning `x.shape[0] > 4`), and loading turning such an output into a constant ([#187391](https://github.com/pytorch/pytorch/pull/187391))
- Fix `torch.export.save` raising `ValueError: not enough values to unpack` for programs with no outputs, such as a method that returns an empty list ([#198724](https://github.com/pytorch/pytorch/pull/198724))
- Fix `torch.export.unflatten` raising `AttributeError` after nested subgraphs were deduplicated (for example under `autocast`), which corrupted module call signatures; the error now also names the failing node ([#199093](https://github.com/pytorch/pytorch/pull/199093))
- Raise a clear `RuntimeError` ("Mutating module parameters while exporting a joint forward/backward graph is not supported ... Only buffers can be mutated") instead of internal assertions when a joint forward/backward export mutates a module parameter ([#186470](https://github.com/pytorch/pytorch/pull/186470))
  <!-- REVIEW: the affected entry points are the private _export_forward_backward and aot_export_module(trace_joint=True); move to not user facing if you do not consider joint export public. -->
- Save and restore fp32 precision settings exactly in `cudnn.flags()`, `mkldnn.flags()`, `torch.export` and `torch.compile`, so settings that inherit from the generic precision are no longer pinned ([#201843](https://github.com/pytorch/pytorch/pull/201843))
- Fix `ExportedProgram.run_decompositions` removing process-global fake-tensor rules (such as the one for `aten.item`) when it exits. `aot_export_joint_simple` inference graphs now preserve the same CompositeImplicitAutograd ops as `torch.export` ([#184052](https://github.com/pytorch/pytorch/pull/184052))
### performance
- Speed up `torch.export.export` for models with many `torch.no_grad()` or `torch.autocast` blocks, from quadratic to roughly linear in the number of blocks (256 blocks: 67.8 s to 3.2 s in the PR's benchmark) ([#204723](https://github.com/pytorch/pytorch/pull/204723))
- Speed up `torch.export.load` for programs with many symbolic shapes by parsing each symbolic expression once instead of quadratically ([#200337](https://github.com/pytorch/pytorch/pull/200337))
### docs
- Document that `torch.export.export` does not record a `torch.autocast` entered outside the module, and how to keep it ([#205170](https://github.com/pytorch/pytorch/pull/205170))
### devs
### not user facing
- Route fake tensor registrations through Python callbacks for the experimental C++ fake tensor ([#190248](https://github.com/pytorch/pytorch/pull/190248))
- Replace deprecated `_check_is_size` calls with explicit non-negative checks in export patches and Inductor tests ([#201149](https://github.com/pytorch/pytorch/pull/201149))
- Narrow fake mode lookups to a Python `FakeTensorMode` where callers need one ([#204151](https://github.com/pytorch/pytorch/pull/204151))
- Pickle C++ fake tensors by metadata in the Dynamo, Inductor and export picklers ([#200130](https://github.com/pytorch/pytorch/pull/200130))
- Route Triton-only pass sites through a user-kernel higher-order-op registry so other kernel DSLs can plug in ([#202442](https://github.com/pytorch/pytorch/pull/202442))
- Add fake tensor accessor helpers that handle both Python and C++ fake tensors ([#193750](https://github.com/pytorch/pytorch/pull/193750))
- Track C++ fake tensors in non-strict export leak detection ([#200134](https://github.com/pytorch/pytorch/pull/200134))
### security
