
# Release notes worksheet: dataloader_frontend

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

## dataloader_frontend
### bc breaking
- Remove the deprecated `RoutedDecoder` datapipe, `.routed_decode()` and `torch.utils.data.datapipes.utils.decoder` ([#204066](https://github.com/pytorch/pytorch/pull/204066))

  They had warned since 1.12, and their default handlers unpickled untrusted data. There is no replacement; decode samples in your own function.

  Version 2.15:
  ```python
  dp = IterableWrapper(pairs).routed_decode()  # FutureWarning
  ```

  Version 2.16:
  ```python
  dp = IterableWrapper(pairs).routed_decode()  # AttributeError
  dp = IterableWrapper(pairs).map(my_decode_fn)
  ```
### deprecation
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### not user facing
- Enable more tests on s390x ([#198886](https://github.com/pytorch/pytorch/pull/198886))
- Move GPU-using core tests out of GENERIC test classes ([#203737](https://github.com/pytorch/pytorch/pull/203737))
- Fix multiprocessing tests under the Python 3.14 forkserver default ([#202808](https://github.com/pytorch/pytorch/pull/202808))
- Skip unsupported nested tensor tests under the C++ FakeTensor ([#205364](https://github.com/pytorch/pytorch/pull/205364))
### security
