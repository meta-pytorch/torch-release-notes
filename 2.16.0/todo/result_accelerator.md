
# Release notes worksheet: accelerator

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

## accelerator
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
- Fix `torch.amp.GradScaler()` silently disabling itself on non-CUDA accelerators such as XPU and MPS: the default `device` is now the current accelerator instead of `"cuda"`, so loss scaling is now enabled there. CUDA and CPU-only builds are unchanged ([#196195](https://github.com/pytorch/pytorch/pull/196195))
  <!-- REVIEW: on XPU and MPS a default GradScaler() now turns on loss scaling where it used to be disabled, which changes training results; consider moving this to bc breaking to match ShardedGradScaler (#200621). -->
- Fix entering a `torch.Stream` context not switching the current device when that stream was already the current stream on its device ([#203167](https://github.com/pytorch/pytorch/pull/203167))
### performance
### docs
- Add a guide for out-of-tree accelerator backend developers on reusing PyTorch's upstream test suite: hardware classification, adapting tests to backend capabilities, and an incremental bring-up workflow ([#189376](https://github.com/pytorch/pytorch/pull/189376))
### devs
- Add inter-process sharing to `c10::Event` (`ipcHandle()` and `reconstructFromIPCHandle()`) and the matching `getEventIPCHandle` and `reconstructEventFromIPCHandle` hooks on `DeviceGuardImplInterface`, so accelerator backends can implement IPC events ([#193111](https://github.com/pytorch/pytorch/pull/193111))
- Let out-of-tree backends configure `@modules`-based test suites with `module_overrides` and `module_allowlist`, as `@ops` already supports with `op_overrides` and `op_allowlist`, and declare per-device dtypes with `ModuleInfo.dtypesIf` ([#189387](https://github.com/pytorch/pytorch/pull/189387))
- Add the `PYTORCH_TEST_EXCLUDE_HW_CLASSIFICATION` environment variable to skip test classes by their `hw_classification` label ([#203694](https://github.com/pytorch/pytorch/pull/203694))
### not user facing
### security
