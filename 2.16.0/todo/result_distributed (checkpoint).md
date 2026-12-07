
# Release notes worksheet: distributed (checkpoint)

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

## distributed (checkpoint)
### bc breaking
### deprecation
### new features
### improvements
- Support dequantizing compressed-tensors MXFP4 weights (`weight_packed`/`weight_scale`) in `QuantizedHuggingFaceStorageReader` ([#201291](https://github.com/pytorch/pytorch/pull/201291))
  <!-- REVIEW: label `release notes: distributed (checkpoint)` -->
- Report the exit code or signal of a crashed async checkpoint process instead of `Exit code: None`, and enable `faulthandler` in that process so native crashes print Python stack traces ([#205932](https://github.com/pytorch/pytorch/pull/205932))
  <!-- REVIEW: label `release notes: distributed (checkpoint)` -->
### bug fixes
- Fix staging a DTensor whose local tensor is a view with a nonzero storage offset in `StateDictStager` and `DefaultStager`, which raised `Attempted to call copy_() on an invalid python storage.`, and fix creating a CPU copy of a state dict dropping the tensor subclass of such wrapper tensors ([#204440](https://github.com/pytorch/pytorch/pull/204440))
- Fix `set_optimizer_state_dict` with `flatten_optimizer_state_dict=True` and `strict=True` to raise `Missing optimizer state for parameter '<name>'`, as the non-flattened path does, instead of failing later in `optimizer.load_state_dict()` ([#192239](https://github.com/pytorch/pytorch/pull/192239))
  <!-- REVIEW: label `release notes: distributed (checkpoint)`; fixes #192224 -->
- Fix saving non-contiguous tensors (such as transposed views) with `HuggingFaceStorageWriter`, which failed with `You are trying to save a non contiguous tensor` ([#200958](https://github.com/pytorch/pytorch/pull/200958))
  <!-- REVIEW: label `release notes: distributed (checkpoint)` -->
- Fix `QuantizedHuggingFaceStorageReader` loading only part of each MXFP4 tensor, which left most expert weights at their initial values ([#200408](https://github.com/pytorch/pytorch/pull/200408))
  <!-- REVIEW: label `release notes: distributed (checkpoint)`; fixes #200365 -->
- Fix `get_optimizer_state_dict` and `get_state_dict` raising for parameters whose `grad_dtype` differs from their dtype ([#191925](https://github.com/pytorch/pytorch/pull/191925))
  <!-- REVIEW: label `release notes: distributed (checkpoint)`; fixes #191918 -->
- Fix Hugging Face safetensors consolidation writing invalid headers for index entries with no saved tensor; such entries are now skipped with a warning ([#202990](https://github.com/pytorch/pytorch/pull/202990))
  <!-- REVIEW: label `release notes: distributed (checkpoint)` -->
- Fix `FileSystemWriter` reporting a save as successful when a background writer thread failed, which published `.metadata` for missing items and surfaced only as a `KeyError` at load time ([#191899](https://github.com/pytorch/pytorch/pull/191899))
  <!-- REVIEW: label `release notes: distributed (checkpoint)`; fixes #191391 -->
### performance
- Speed up `FsspecReader` loads from async fsspec filesystems (e.g. `gs://`, `s3://`) by batching reads through `cat_ranges`, prefetching batches, and copying into destination tensors in parallel (5x-36x faster on GCS in the PR's benchmarks); pass `batched=False` to keep the previous read path ([#194881](https://github.com/pytorch/pytorch/pull/194881))
  <!-- REVIEW: label `release notes: distributed (checkpoint)` -->
### docs
- Fix broken HuggingFace storage directives in the distributed checkpoint docs, mark `save_state_dict`/`load_state_dict` deprecated, and document the public DCP types ([#200873](https://github.com/pytorch/pytorch/pull/200873))
  <!-- REVIEW: labels `release notes: distributed (checkpoint)` and `(rpc)`; DCP docs only -->
### devs
### not user facing
- Port distributed and `_shard` tests to Intel GPUs ([#195612](https://github.com/pytorch/pytorch/pull/195612), [#195952](https://github.com/pytorch/pytorch/pull/195952))
- Reuse worker processes in DTensor, checkpoint `state_dict` and ZeRO tests ([#199539](https://github.com/pytorch/pytorch/pull/199539))
- Add hardware classification and capability-based gating to distributed checkpoint tests ([#193525](https://github.com/pytorch/pytorch/pull/193525), [#193100](https://github.com/pytorch/pytorch/pull/193100))
- Remove the unused private `torch.distributed.checkpoint._experimental` package ([#195683](https://github.com/pytorch/pytorch/pull/195683))
  <!-- REVIEW: label `release notes: distributed (checkpoint)`; private package not re-exported and absent from earlier release notes -->
### security
