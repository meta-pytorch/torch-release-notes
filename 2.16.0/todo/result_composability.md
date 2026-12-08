
# Release notes worksheet: composability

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

## composability
### bc breaking
### deprecation
### new features
- Add an experimental C++ `FakeTensorMode`: with `CPP_FAKETENSOR=1`, `FakeTensorMode()` returns `torch._subclasses.fake_tensor.CppFakeTensorMode`, which `torch.compile`, `make_fx`, AOTAutograd and `torch.export` can trace with ([#203092](https://github.com/pytorch/pytorch/pull/203092), [#205160](https://github.com/pytorch/pytorch/pull/205160), [#204979](https://github.com/pytorch/pytorch/pull/204979), [#203093](https://github.com/pytorch/pytorch/pull/203093), [#203664](https://github.com/pytorch/pytorch/pull/203664), [#203666](https://github.com/pytorch/pytorch/pull/203666), [#203853](https://github.com/pytorch/pytorch/pull/203853), [#203957](https://github.com/pytorch/pytorch/pull/203957), [#204464](https://github.com/pytorch/pytorch/pull/204464), [#204492](https://github.com/pytorch/pytorch/pull/204492), [#204658](https://github.com/pytorch/pytorch/pull/204658), [#204659](https://github.com/pytorch/pytorch/pull/204659), [#204693](https://github.com/pytorch/pytorch/pull/204693), [#204694](https://github.com/pytorch/pytorch/pull/204694), [#204695](https://github.com/pytorch/pytorch/pull/204695), [#204719](https://github.com/pytorch/pytorch/pull/204719), [#204720](https://github.com/pytorch/pytorch/pull/204720), [#204730](https://github.com/pytorch/pytorch/pull/204730), [#204813](https://github.com/pytorch/pytorch/pull/204813), [#204814](https://github.com/pytorch/pytorch/pull/204814), [#204892](https://github.com/pytorch/pytorch/pull/204892), [#204897](https://github.com/pytorch/pytorch/pull/204897), [#204902](https://github.com/pytorch/pytorch/pull/204902), [#204903](https://github.com/pytorch/pytorch/pull/204903), [#204904](https://github.com/pytorch/pytorch/pull/204904), [#204905](https://github.com/pytorch/pytorch/pull/204905), [#204906](https://github.com/pytorch/pytorch/pull/204906), [#204937](https://github.com/pytorch/pytorch/pull/204937), [#204938](https://github.com/pytorch/pytorch/pull/204938), [#204939](https://github.com/pytorch/pytorch/pull/204939), [#204940](https://github.com/pytorch/pytorch/pull/204940), [#204946](https://github.com/pytorch/pytorch/pull/204946), [#205161](https://github.com/pytorch/pytorch/pull/205161))
  <!-- REVIEW: opt-in and unfinished; announce in 2.16 or keep in not user facing? -->
### improvements
- Add a core ATen decomposition for `aten._trilinear` (used by `nn.Bilinear`) so Inductor lowers it to batched matmuls ([#202958](https://github.com/pytorch/pytorch/pull/202958))
- Add meta implementations for `torch.histogram`, so it works with fake tensors, export and symbolic tracing ([#202037](https://github.com/pytorch/pytorch/pull/202037))
- Propagate `c10::BackendMeta` from real tensors to fake tensors, so PrivateUse1 backends keep their backend metadata under `torch.compile` ([#186324](https://github.com/pytorch/pytorch/pull/186324))
### bug fixes
- Fix compiled `softshrink`, `native_dropout_backward` and `multi_margin_loss` decompositions to match eager ([#200802](https://github.com/pytorch/pytorch/pull/200802), [#200642](https://github.com/pytorch/pytorch/pull/200642), [#204638](https://github.com/pytorch/pytorch/pull/204638))
- Fix wrong strides from the `nn.TransformerEncoderLayer` fast-path meta kernel and an `AttributeError` in `_weight_int4pack_mm` on plain meta tensors ([#194044](https://github.com/pytorch/pytorch/pull/194044), [#200662](https://github.com/pytorch/pytorch/pull/200662))
- Treat `uint8` indices as masks and reject `int8` indices with `IndexError` in fake/meta `index` and `index_put` ([#201374](https://github.com/pytorch/pytorch/pull/201374))
- Fix `torch.library.custom_op` and `register_kernel` with several `device_types` running the last device's kernel everywhere ([#202566](https://github.com/pytorch/pytorch/pull/202566))
- Fix `torch.compile(dynamic=True)` crashes in `scatter`/`scatter_add` with `out=` and in `squeeze_(dim)` ([#194611](https://github.com/pytorch/pytorch/pull/194611), [#202603](https://github.com/pytorch/pytorch/pull/202603))
- Raise `NotImplementedError` in compiled `torch.rand`, `rand_like` and `uniform_` for integer, `bool` and float8 dtypes, as eager does ([#202359](https://github.com/pytorch/pytorch/pull/202359))
- Fix `make_fx` of `run_and_save_rng_state` on out-of-tree backends, and fake tracing on `xpu`/`mps` in builds without them ([#205635](https://github.com/pytorch/pytorch/pull/205635), [#203200](https://github.com/pytorch/pytorch/pull/203200))
- Fix `storage_offset()` returning 0 for tensors made symbolic by `resize_` or `_make_wrapper_subclass` ([#199565](https://github.com/pytorch/pytorch/pull/199565))
- Make `copy.copy` of `OpOverload`, `OpOverloadPacket` and `HigherOrderOperator` return the operator itself, like `copy.deepcopy` ([#200954](https://github.com/pytorch/pytorch/pull/200954))
- Fix FakeTensor shape inference for the `log_sigmoid_forward` buffer on MPS and out-of-tree (PrivateUse1) backends, which made `torch.compile` and export fail with `MetadataMismatchError ... Shapes torch.Size([0]) and torch.Size([4]) are not equal!` ([#197530](https://github.com/pytorch/pytorch/pull/197530))
### performance
- Speed up `FakeTensorMode` for custom ops and for dispatch cache hits under dynamic shapes ([#202552](https://github.com/pytorch/pytorch/pull/202552), [#192047](https://github.com/pytorch/pytorch/pull/192047))
### docs
### devs
- `FakeTensorConverter.from_meta_and_device` now raises `AssertionError` for a tensor that is already fake ([#202699](https://github.com/pytorch/pytorch/pull/202699))
### not user facing
- Add C++ meta kernels for `add`, `add_`, `sub`, `mul`, `div`, `alias`, `bitwise_and`, `le`, `eq` and `ne` for the in-progress C++ FakeTensor ([#198796](https://github.com/pytorch/pytorch/pull/198796), [#198797](https://github.com/pytorch/pytorch/pull/198797), [#198798](https://github.com/pytorch/pytorch/pull/198798), [#198799](https://github.com/pytorch/pytorch/pull/198799), [#198800](https://github.com/pytorch/pytorch/pull/198800), [#198929](https://github.com/pytorch/pytorch/pull/198929), [#198930](https://github.com/pytorch/pytorch/pull/198930), [#198931](https://github.com/pytorch/pytorch/pull/198931), [#198932](https://github.com/pytorch/pytorch/pull/198932), [#198933](https://github.com/pytorch/pytorch/pull/198933), [#198934](https://github.com/pytorch/pytorch/pull/198934))
- Refactor the C++ FakeTensor dispatch tables, record the ops Python decomposes under static shapes, and register rng prim tags with the dispatcher so the C++ FakeTensor skips constant-propagating `philox_rand` ([#204245](https://github.com/pytorch/pytorch/pull/204245), [#203953](https://github.com/pytorch/pytorch/pull/203953), [#200174](https://github.com/pytorch/pytorch/pull/200174))
- Make `test_fake_tensor.py` device-agnostic ([#195015](https://github.com/pytorch/pytorch/pull/195015))
- Normalize the experimental FFT prims' outputs to their declared contiguous layouts ([#200679](https://github.com/pytorch/pytorch/pull/200679))
- Preserve the requested inverse length in the private `torch._refs` iSTFT reference ([#202148](https://github.com/pytorch/pytorch/pull/202148))
- Accept `float16` and `bfloat16` FFT inputs on MTIA ([#201221](https://github.com/pytorch/pytorch/pull/201221))
- Make the MXFP8 `quantize_tensor` CuTeDSL kernel's block size generic (no behavior change) ([#203460](https://github.com/pytorch/pytorch/pull/203460))
- Find C++ `FakeTensorMode`s in `maybe_get_fake_mode`, `detect_fake_mode` and `active_fake_mode` ([#203665](https://github.com/pytorch/pytorch/pull/203665))
### security
