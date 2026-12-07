
# Release notes worksheet: autograd_frontend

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

## autograd_frontend
### bc breaking
### deprecation
### new features
- [autograd] Add disallow_implicit_grad_accumulation to backward ([#203413](https://github.com/pytorch/pytorch/pull/203413))
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
- [autograd] Support Mapping and OrderedDict inputs for autograd.grad and autograd.backward ([#178500](https://github.com/pytorch/pytorch/pull/178500))
### not user facing
- [native-dsl] Use `has_torch_function` in place of `check_has_torch_function` in `const_data_ptr` ([#199781](https://github.com/pytorch/pytorch/pull/199781))
- Optimize mean backward by dividing before expansion ([#202976](https://github.com/pytorch/pytorch/pull/202976))
### security
