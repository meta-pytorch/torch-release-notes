
# Release notes worksheet: distributed (rpc)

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

## distributed (rpc)
### bc breaking
### deprecation
- Deprecate `torch.distributed.rpc` ([#203464](https://github.com/pytorch/pytorch/pull/203464))

  `torch.distributed.rpc` (the TensorPipe agent, RRef, distributed autograd, `DistributedOptimizer` and `RemoteModule`) has had no feature work in years, and its TensorPipe dependency is unmaintained. It will be removed in a future release. `init_rpc` now emits a `FutureWarning` once per process. For new code, use an alternative such as [Monarch](https://meta-pytorch.org/monarch/), [Ray](https://docs.ray.io/) or [gRPC](https://grpc.io/). There is no drop-in replacement for distributed autograd, `DistributedOptimizer` or RRef; existing users should pin a PyTorch release that still includes them.

  Version 2.15:
  ```python
  >>> import torch.distributed.rpc as rpc
  >>> rpc.init_rpc("worker0", rank=0, world_size=1)
  >>> rpc.rpc_sync("worker0", torch.add, args=(torch.ones(2), 1))
  tensor([2., 2.])
  ```

  Version 2.16:
  ```python
  >>> import torch.distributed.rpc as rpc
  >>> rpc.init_rpc("worker0", rank=0, world_size=1)
  FutureWarning: torch.distributed.rpc is deprecated since 2.16 and will be removed in a future version. See https://docs.pytorch.org/docs/main/distributed/rpc.html for alternatives.
  >>> rpc.rpc_sync("worker0", torch.add, args=(torch.ones(2), 1))
  tensor([2., 2.])
  ```
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### not user facing
- Mark unused parameters in distributed RPC and autograd C++ code ([#199463](https://github.com/pytorch/pytorch/pull/199463))
### security
