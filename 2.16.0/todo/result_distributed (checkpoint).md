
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## distributed (checkpoint)
### bc breaking
### deprecation
### new features
### improvements
- Support compressed-tensors MXFP4 weights in `QuantizedHuggingFaceStorageReader` ([#201291](https://github.com/pytorch/pytorch/pull/201291))
- Report the exit code or signal of crashed async checkpoint processes ([#205932](https://github.com/pytorch/pytorch/pull/205932))
### bug fixes
- Fix staging DTensors whose local tensor is an offset view ([#204440](https://github.com/pytorch/pytorch/pull/204440))
- Fix `QuantizedHuggingFaceStorageReader` loading only part of each MXFP4 tensor ([#200408](https://github.com/pytorch/pytorch/pull/200408))
- Fix `set_optimizer_state_dict` with `flatten_optimizer_state_dict=True` not reporting missing state under `strict=True` ([#192239](https://github.com/pytorch/pytorch/pull/192239))
- Fix `get_state_dict` raising for parameters whose `grad_dtype` differs from their dtype ([#191925](https://github.com/pytorch/pytorch/pull/191925))
- Fix `HuggingFaceStorageWriter` with non-contiguous tensors, and invalid headers from safetensors consolidation ([#200958](https://github.com/pytorch/pytorch/pull/200958), [#202990](https://github.com/pytorch/pytorch/pull/202990))
- Fix `FileSystemWriter` reporting success when a writer thread failed ([#191899](https://github.com/pytorch/pytorch/pull/191899))
### performance
- Speed up `FsspecReader` loads from async filesystems such as `gs://` and `s3://` ([#194881](https://github.com/pytorch/pytorch/pull/194881))
### docs
- Fix the DCP Hugging Face storage docs and mark `save_state_dict`/`load_state_dict` deprecated ([#200873](https://github.com/pytorch/pytorch/pull/200873))
### devs
### not user facing
- Port distributed and `_shard` tests to Intel GPUs ([#195612](https://github.com/pytorch/pytorch/pull/195612), [#195952](https://github.com/pytorch/pytorch/pull/195952))
- Reuse worker processes in DTensor, checkpoint `state_dict` and ZeRO tests ([#199539](https://github.com/pytorch/pytorch/pull/199539))
- Add hardware classification and capability-based gating to distributed checkpoint tests ([#193525](https://github.com/pytorch/pytorch/pull/193525), [#193100](https://github.com/pytorch/pytorch/pull/193100))
- Remove the unused private `torch.distributed.checkpoint._experimental` package ([#195683](https://github.com/pytorch/pytorch/pull/195683))
  <!-- REVIEW: label `release notes: distributed (checkpoint)`; private package not re-exported and absent from earlier release notes -->
### security
