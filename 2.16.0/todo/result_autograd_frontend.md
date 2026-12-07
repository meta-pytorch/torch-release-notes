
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
- Add a `disallow_implicit_grad_accumulation` keyword argument to `Tensor.backward`, `torch.autograd.backward` and `torch.autograd.grad` ([#203413](https://github.com/pytorch/pytorch/pull/203413))

  When a tensor feeds more than one differentiable operation, autograd silently sums the gradients of its uses. With `disallow_implicit_grad_accumulation=True`, backward raises a `RuntimeError` at that sum instead. The error names the tensor (op, output index, shape and dtype, or a leaf's shape and dtype) and the node that produced the second gradient; under anomaly mode it also prints that node's forward traceback. Use it to find where gradients are combined, for example to control the precision of the accumulation. The new "Disallowing implicit gradient accumulation" section of the autograd mechanics notes shows how to do the accumulation explicitly. Compiled autograd does not support the flag and raises `NotImplementedError`.

  ```python
  >>> y = torch.ones(2, requires_grad=True)
  >>> (y * y).sum().backward(disallow_implicit_grad_accumulation=True)
  RuntimeError: Gradients would be summed implicitly into a leaf tensor of shape [2] and dtype Float: it already received a gradient, and MulBackward0 produced another. ...
  ```
### improvements
- Accept any `Mapping` of tensors, including an `OrderedDict` such as a `state_dict`, as `inputs` to `torch.autograd.grad`, `torch.autograd.backward` and `Tensor.backward`; `torch.autograd.grad` returns an `OrderedDict` for `OrderedDict` inputs and a `dict` otherwise. Previously only a plain `dict` was accepted ([#178500](https://github.com/pytorch/pytorch/pull/178500))
- Make `torch.utils.checkpoint` device-agnostic: it resolves the default device through `DefaultDeviceType` instead of assuming `"cuda"`, so out-of-tree `privateuse1` backends no longer need to patch its internals ([#196951](https://github.com/pytorch/pytorch/pull/196951))
  <!-- REVIEW: public `torch.utils.checkpoint` behavior for PrivateUse1 backends; 2.15 placed checkpoint under Autograd -->
### bug fixes
### performance
- Make `mean` backward faster and use less memory by dividing the gradient before broadcasting it; the gradient `mean` sends upstream is now an expanded (stride-0) view, as with `sum` ([#202976](https://github.com/pytorch/pytorch/pull/202976))
- Reduce the overhead of reading and writing autograd thread-local state ([#201876](https://github.com/pytorch/pytorch/pull/201876))
  <!-- REVIEW: changes c10 AutogradState TLS, no release notes label; REVIEW: the PR also makes torch.inference_mode stop clearing the active torch.utils.checkpoint.GraphExecGroup, check whether that deserves a note -->
### docs
### devs
### not user facing
### security
