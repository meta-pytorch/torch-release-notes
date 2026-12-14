
# Release notes worksheet: jit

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

## jit
### bc breaking
- Remove the deprecated `torch.jit` frontend APIs `script`, `script_method`, `interface`, `trace`, `trace_module`, `load`, `save`, `freeze`, `optimize_for_inference`, `set_fusion_strategy`, `fork` and `wait`, and TorchScript loading in `torch.load` ([#203621](https://github.com/pytorch/pytorch/pull/203621))

  Calling them raises `AttributeError: module 'torch.jit' has no attribute '<name>'`. `torch.load` raises the `RuntimeError` below for every TorchScript archive, including those from C++ `torch::save`; tensor and `state_dict` checkpoints still load. `ScriptModule`, `CompilationUnit`, `ignore`, `unused`, `is_scripting`, `is_tracing` and C++ `torch::jit::load` remain. Move each use to its replacement, as appropriate: `torch.compile` to speed up a model in Python, `torch.export` to capture a model and save it for deployment, and ExecuTorch for mobile and edge devices. Pass C++ tensors to Python with `torch::pickle_save`, or load old archives with PyTorch 2.15.

  Version 2.15:
  ```python
  >>> torch.jit.save(torch.jit.script(MyModule()), "m.pt")  # FutureWarning
  >>> torch.load("m.pt", weights_only=False)
  RecursiveScriptModule(original_name=MyModule)
  ```

  Version 2.16:
  ```python
  >>> torch.jit.script(MyModule())
  AttributeError: module 'torch.jit' has no attribute 'script'
  >>> torch.load("m.pt", weights_only=False)
  RuntimeError: TorchScript archives are no longer supported by torch.load. ...
  >>> torch.export.save(torch.export.export(MyModule(), (torch.ones(2),)), "m.pt2")
  ```
  <!-- REVIEW: Highlights candidate? -->
### deprecation
- Deprecate `torch.utils.model_dump`, a TorchScript inspector that can run code stored in a model, with no replacement ([#201214](https://github.com/pytorch/pytorch/pull/201214))

  Its functions and command line now emit `FutureWarning`.

  Version 2.15:
  ```python
  >>> torch.utils.model_dump.get_inline_skeleton()  # no warning
  ```

  Version 2.16:
  ```python
  >>> torch.utils.model_dump.get_inline_skeleton()
  FutureWarning: torch.utils.model_dump is deprecated and will be removed ...
  ```
### new features
### improvements
- Support float8, float4 and unsigned dtypes in the C++ unpickler, and pickling in the lite interpreter ([#199208](https://github.com/pytorch/pytorch/pull/199208), [#203382](https://github.com/pytorch/pytorch/pull/203382))
- Add C++ flag `torch_jit_release_simple_executor_graph` to free compiled executor graphs ([#200948](https://github.com/pytorch/pytorch/pull/200948))
- Show element types in custom-op schema errors for lists and tuples ([#199351](https://github.com/pytorch/pytorch/pull/199351))
### bug fixes
- Fix wrong results from fused float32 `round` in NNC, negative-`dim` `narrow` in Static Runtime and C++ `Module::deepcopy(device)` ([#204436](https://github.com/pytorch/pytorch/pull/204436), [#200415](https://github.com/pytorch/pytorch/pull/200415), [#201847](https://github.com/pytorch/pytorch/pull/201847))
### performance
- Speed up TorchScript alias analysis and C++ (un)pickling ([#196842](https://github.com/pytorch/pytorch/pull/196842), [#202247](https://github.com/pytorch/pytorch/pull/202247), [#202672](https://github.com/pytorch/pytorch/pull/202672))
### docs
### devs
- Support building NNC against LLVM 24, keeping FMA fusion ([#201870](https://github.com/pytorch/pytorch/pull/201870), [#203859](https://github.com/pytorch/pytorch/pull/203859), [#201871](https://github.com/pytorch/pytorch/pull/201871))
### not user facing
- Add C++ helpers for SymInt-aware elementwise binary meta kernels ([#198875](https://github.com/pytorch/pytorch/pull/198875))
- Remove uses of `__ubsan_ignore_float_divide_by_zero__` ([#194076](https://github.com/pytorch/pytorch/pull/194076))
- Remove obsolete `C10_MOBILE` special cases from core ([#203034](https://github.com/pytorch/pytorch/pull/203034))
- Share the scalar-to-tensor argument allowlist between ATen and the Python argument parser ([#204303](https://github.com/pytorch/pytorch/pull/204303))
- Port the ideep eltwise operators into ATen ([#205709](https://github.com/pytorch/pytorch/pull/205709))
- Add `stacklevel=2` to TorchScript deprecation warnings; every API it touched is removed from the public `torch.jit` namespace in 2.16 ([#200204](https://github.com/pytorch/pytorch/pull/200204))
- Fix `NameError` when scripting `torch.jit.strict_fusion` on Python 3.14; `torch.jit.script` is no longer public in 2.16 ([#199780](https://github.com/pytorch/pytorch/pull/199780))
### security
