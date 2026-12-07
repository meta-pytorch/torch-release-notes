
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## jit
### bc breaking
- Remove the deprecated public TorchScript frontend APIs: `torch.jit.script`, `script_method`, `interface`, `trace`, `trace_module`, `load`, `save`, `freeze`, `optimize_for_inference`, `set_fusion_strategy`, `fork` and `wait`; `torch.load` no longer loads TorchScript archives ([#203621](https://github.com/pytorch/pytorch/pull/203621))

  These APIs have emitted a `FutureWarning` since they were deprecated in an earlier release (for example, "`torch.jit.script` is deprecated. Please switch to `torch.compile` or `torch.export`."). Calling any of them now raises `AttributeError: module 'torch.jit' has no attribute '<name>'`. `torch.load` no longer dispatches TorchScript ZIP archives to `torch.jit.load`, in either `weights_only` mode, and raises `RuntimeError: TorchScript archives are no longer supported by torch.load`. This includes archives that C++ `torch::save` writes for tensors, modules or optimizers; use `torch::pickle_save` for C++-to-Python tensor interchange. Ordinary tensor and `state_dict` checkpoints still load. `torch.jit.ScriptModule`, `torch.jit.CompilationUnit`, `torch.jit.ignore`, `torch.jit.unused`, `torch.jit.is_scripting` and `torch.jit.is_tracing` remain, as do native C++ `torch::jit::load`/`torch::save`. To load a legacy archive, use PyTorch 2.15 or earlier. To migrate, re-export the original model with `torch.export` and save it with `torch.export.save`.

  Version 2.15:
  ```python
  >>> m = torch.jit.script(MyModule())
  FutureWarning: `torch.jit.script` is deprecated. Please switch to `torch.compile` or `torch.export`.
  >>> torch.jit.save(m, "m.pt")
  FutureWarning: `torch.jit.save` is deprecated. Please switch to `torch.export`.
  >>> torch.load("m.pt", weights_only=False)
  UserWarning: 'torch.load' received a zip file that looks like a TorchScript archive dispatching to 'torch.jit.load' (call 'torch.jit.load' directly to silence this warning)
  FutureWarning: `torch.jit.load` is deprecated. Please switch to `torch.export`.
  RecursiveScriptModule(original_name=MyModule)
  ```

  Version 2.16:
  ```python
  >>> torch.jit.script(MyModule())
  AttributeError: module 'torch.jit' has no attribute 'script'
  >>> torch.load("m.pt", weights_only=False)  # archive saved by 2.15
  RuntimeError: TorchScript archives are no longer supported by torch.load. Use an older PyTorch version to load a legacy archive, or migrate the original model to torch.export and use torch.export.load.

  >>> # Migration
  >>> ep = torch.export.export(MyModule(), (torch.ones(2),))
  >>> torch.export.save(ep, "m.pt2")
  >>> torch.export.load("m.pt2").module()(torch.ones(2))
  tensor([2., 2.])
  ```
  <!-- REVIEW: Labels on the PR are quantization and releng, so confirm jit is the right home. The PR also removes the private NNAPI conversion path and TorchScript-only docs, and it temporarily drops BERT_pytorch and eleven Detectron2 models from the Inductor TorchBench runs. Decide whether this belongs in Highlights. -->
### deprecation
- Deprecate `torch.utils.model_dump` ([#201214](https://github.com/pytorch/pytorch/pull/201214))

  `torch.utils.model_dump`, a tool for inspecting TorchScript models, is deprecated along with TorchScript and will be removed in a future release. Every function in its public API (`get_storage_info`, `hierarchical_pickle`, `get_model_info`, `get_inline_skeleton`, `burn_in_info` and `get_info_and_burn_skeleton`) now emits a `FutureWarning`, and the warning from the `python -m torch.utils.model_dump` command line changed from `UserWarning` to `FutureWarning`. The tool is unsafe on untrusted models: inspecting a model can run code stored in it. There is no replacement; stop using the module.

  Version 2.15:
  ```python
  >>> import warnings; warnings.simplefilter("default")
  >>> import torch.utils.model_dump as model_dump
  >>> skeleton = model_dump.get_inline_skeleton()  # no warning
  ```

  Version 2.16:
  ```python
  >>> import warnings; warnings.simplefilter("default")
  >>> import torch.utils.model_dump as model_dump
  >>> skeleton = model_dump.get_inline_skeleton()
  FutureWarning: torch.utils.model_dump is deprecated and will be removed in a future PyTorch release. It is unsafe to use on untrusted models as it can execute arbitrary code.
  ```
### new features
### improvements
- Point TorchScript deprecation warnings (`torch.jit.script`, `trace`, `save`, `load`, `freeze`, `fork` and others) at the caller's line instead of a line inside `torch/jit/`, so each call site gets its own warning ([#200204](https://github.com/pytorch/pytorch/pull/200204))
- Support `_rebuild_tensor_v3` in the C++ unpickler, so C++ loaders keep the dtype of tensors that Python pickles that way, such as float8, float4 and unsigned 16/32/64-bit integer tensors ([#199208](https://github.com/pytorch/pytorch/pull/199208))
- Support `torch::jit::pickle_save`, `pickle_load` and `pickle_load_obj` in the lite interpreter (mobile) runtime, where they previously threw "not supported on mobile" ([#203382](https://github.com/pytorch/pytorch/pull/203382))
- Add the C++ flag `torch_jit_release_simple_executor_graph` (default off), which frees the simple graph executor's copy of the TorchScript graph once its execution plan is built ([#200948](https://github.com/pytorch/pytorch/pull/200948))
- Make the deprecated `guard_size_oblivious` a thin wrapper over `guard_or_false`/`guard_or_true` and remove the remaining size-oblivious reasoning from symbolic shapes (the `size_oblivious` arguments of `ShapeEnv` methods, `ShapeEnv.size_like`); `torch._check_is_size` is now equivalent to `torch._check(i >= 0)` ([#205790](https://github.com/pytorch/pytorch/pull/205790))
  <!-- REVIEW: label `release notes: jit`; the change is in symbolic shapes, so fx or composability may be a better home; `guard_size_oblivious` already raised the same `FutureWarning` in 2.15 (verified), but its answers change, so the owner may want bc breaking -->
- Report element types in schema-mismatch errors for `list` and `tuple` arguments, e.g. `found type 'immutable_list(SymInt, SymInt)'` instead of `'immutable_list'` when a custom op declared `int[]` receives symbolic integers ([#199351](https://github.com/pytorch/pytorch/pull/199351))
- Propagate `c10::BackendMeta` from real tensors to fake tensors, so PrivateUse1 backends keep their backend metadata under `torch.compile` ([#186324](https://github.com/pytorch/pytorch/pull/186324))
### bug fixes
- Fix `torch.jit.script` raising `NameError: name 'Any' is not defined` on Python 3.14 for code that uses `torch.jit.strict_fusion` ([#199780](https://github.com/pytorch/pytorch/pull/199780))
- Fix fused float32 `torch.round` on CPU returning `0.0` (or garbage) in the NNC LLVM backend ([#204436](https://github.com/pytorch/pytorch/pull/204436))
- Fix `narrow` with a negative `dim` in Static Runtime and NativeRT, which read out of bounds and returned wrong results ([#200415](https://github.com/pytorch/pytorch/pull/200415))
- Fix C++ `torch::jit::Module::deepcopy(device)` returning aliases of tensors already on the target device instead of copies, so changes to the copy no longer change the original ([#201847](https://github.com/pytorch/pytorch/pull/201847))
### performance
- Speed up TorchScript alias analysis by caching wildcard lookups per type, and the C++ unpickler by pre-sizing dicts ([#196842](https://github.com/pytorch/pytorch/pull/196842), [#202247](https://github.com/pytorch/pytorch/pull/202247))
- Speed up pickling of many tensors in the TorchScript `Pickler` by caching per-tensor global lookups; the pickled bytes are unchanged ([#202672](https://github.com/pytorch/pytorch/pull/202672))
### docs
### devs
- Support building the NNC LLVM backend against LLVM 24 ([#201870](https://github.com/pytorch/pytorch/pull/201870), [#203859](https://github.com/pytorch/pytorch/pull/203859))
- Preserve FMA fusion in the NNC LLVM backend when building against LLVM 24 ([#201871](https://github.com/pytorch/pytorch/pull/201871))
### not user facing
- Add C++ helpers for SymInt-aware elementwise binary meta kernels ([#198875](https://github.com/pytorch/pytorch/pull/198875))
- Remove uses of `__ubsan_ignore_float_divide_by_zero__` ([#194076](https://github.com/pytorch/pytorch/pull/194076))
- Remove obsolete `C10_MOBILE` special cases from core ([#203034](https://github.com/pytorch/pytorch/pull/203034))
- Share the scalar-to-tensor argument allowlist between ATen and the Python argument parser ([#204303](https://github.com/pytorch/pytorch/pull/204303))
- Port the ideep eltwise operators into ATen ([#205709](https://github.com/pytorch/pytorch/pull/205709))
### security
