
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
### deprecation
- Deprecate torch.utils.model_dump public APIs with FutureWarning ([#201214](https://github.com/pytorch/pytorch/pull/201214))
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
- Memoize AliasDb::tryGetOrCreateWildcard by TypePtr to cut redundant wildcard resolution (#196842) ([#196842](https://github.com/pytorch/pytorch/pull/196842))
- Support `_rebuild_tensor_v3` in the C++ unpickler (#199208) ([#199208](https://github.com/pytorch/pytorch/pull/199208))
- [jit] Add stacklevel=2 to TorchScript deprecation warnings. ([#200204](https://github.com/pytorch/pytorch/pull/200204))
- C++ helpers for SymInt-aware elementwise binary meta kernels ([#198875](https://github.com/pytorch/pytorch/pull/198875))
- Fix narrow dim wrapping in static runtimes ([#200415](https://github.com/pytorch/pytorch/pull/200415))
- [jit] Add flag to release SimpleGraphExecutorImpl's base graph after compilation ([#200948](https://github.com/pytorch/pytorch/pull/200948))
- [AI Codemod][PerfAICT] Pre-size dict in Unpickler::readInstruction to avoid rehash during fill (#202233) ([#202247](https://github.com/pytorch/pytorch/pull/202247))
- ✅ [jit][py3.14] Fix strict_fusion and local-annotation jit tests (#199780) ([#199780](https://github.com/pytorch/pytorch/pull/199780))
- [pytorch] Fix LLVM 24 `CreateMalloc` call (#201870) ([#201870](https://github.com/pytorch/pytorch/pull/201870))
- [PyTorch] Support pickle_save and pickle_load in lightweight runtimes (#203382) ([#203382](https://github.com/pytorch/pytorch/pull/203382))
- [pytorch] Pass `LLVMContext` to `PassBuilder` on LLVM 24 ([#203859](https://github.com/pytorch/pytorch/pull/203859))
- [tensorexpr] Call `nearbyintf`, not `nearbyint`, for float `kRound` in LLVM codegen ([#204436](https://github.com/pytorch/pytorch/pull/204436))
- [cleanup] remove `__ubsan_ignore_float_divide_by_zero__` ([#194076](https://github.com/pytorch/pytorch/pull/194076))
### not user facing
- [PyTorch] Remove obsolete C10_MOBILE special cases from core (#203034) ([#203034](https://github.com/pytorch/pytorch/pull/203034))
- [ATen] Share the scalar-to-tensor argument whitelist ([#204303](https://github.com/pytorch/pytorch/pull/204303))
- [mkldnn][3/N] Port ideep eltwise operators into ATen ([#205709](https://github.com/pytorch/pytorch/pull/205709))
### security
