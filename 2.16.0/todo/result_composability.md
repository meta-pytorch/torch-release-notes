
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
   request. One approving review is enough to merge.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "not user facing" is published.

## composability
### bc breaking
### deprecation
### new features
- Add an experimental C++ implementation of `FakeTensorMode`. With the environment variable `CPP_FAKETENSOR=1` set, `FakeTensorMode()` constructs the C++ mode, `torch._subclasses.fake_tensor.CppFakeTensorMode`, and `torch.compile` traces with it. It converts real tensors to fakes and runs ops on them through Meta kernels (dense and sparse), Python decompositions and `CompositeImplicitAutograd` kernels, prim meta implementations, `FakeTensorMode`'s op implementations, and registered custom fake kernels. It follows Python's common-device rules and `allow_non_fake_inputs` setting, and uses native fast paths for symbolic binary ops ([#203092](https://github.com/pytorch/pytorch/pull/203092), [#203093](https://github.com/pytorch/pytorch/pull/203093), [#203664](https://github.com/pytorch/pytorch/pull/203664), [#203666](https://github.com/pytorch/pytorch/pull/203666), [#203853](https://github.com/pytorch/pytorch/pull/203853), [#203957](https://github.com/pytorch/pytorch/pull/203957), [#204464](https://github.com/pytorch/pytorch/pull/204464), [#204492](https://github.com/pytorch/pytorch/pull/204492), [#204658](https://github.com/pytorch/pytorch/pull/204658), [#204659](https://github.com/pytorch/pytorch/pull/204659), [#204693](https://github.com/pytorch/pytorch/pull/204693), [#204694](https://github.com/pytorch/pytorch/pull/204694), [#204730](https://github.com/pytorch/pytorch/pull/204730), [#204897](https://github.com/pytorch/pytorch/pull/204897), [#204903](https://github.com/pytorch/pytorch/pull/204903), [#205161](https://github.com/pytorch/pytorch/pull/205161))
  <!-- REVIEW: This is opt-in and unfinished; confirm the owners want to announce it in 2.16 rather than keep it in not user facing, and check the CPP_FAKETENSOR wording (verified only that FakeTensorMode() returns CppFakeTensorMode on the RC with the variable set). -->
- Return the native C++ fake tensor mode from `FakeTensorMode()` when `torch._dynamo.config.use_cpp_fake_tensor` (env `CPP_FAKETENSOR=1`) is enabled ([#205160](https://github.com/pytorch/pytorch/pull/205160))
### improvements
- Add a decomposition for `aten._trilinear`, the op behind `torch.nn.functional.bilinear` and `nn.Bilinear`, and include it in the core ATen decompositions, so Inductor lowers it to batched matmuls instead of falling back to the ATen kernel ([#202958](https://github.com/pytorch/pytorch/pull/202958))
- Handle lift conversion and initial lift constants in the native C++ fake tensor mode ([#204695](https://github.com/pytorch/pytorch/pull/204695))
- Create constants from numbers-as-tensors operations in the native C++ fake tensor mode ([#204892](https://github.com/pytorch/pytorch/pull/204892))
- Propagate constants and invalidate written aliases in the native C++ fake tensor mode ([#204719](https://github.com/pytorch/pytorch/pull/204719))
- Support symbolic shapes and data-dependent outputs in the native C++ fake tensor mode ([#204720](https://github.com/pytorch/pytorch/pull/204720))
- Propagate shadow real tensors through native dispatch in the native C++ fake tensor mode ([#204813](https://github.com/pytorch/pytorch/pull/204813))
- Support trivial fake implementations and the unsafe kernel fallback in the native C++ fake tensor mode ([#204814](https://github.com/pytorch/pytorch/pull/204814))
- Honor Python Meta overrides during dispatch in the native C++ fake tensor mode ([#204902](https://github.com/pytorch/pytorch/pull/204902))
- Convert real tensor views to fakes in the native C++ fake tensor mode ([#204904](https://github.com/pytorch/pytorch/pull/204904))
- Convert real sparse tensors to fakes in the native C++ fake tensor mode ([#204905](https://github.com/pytorch/pytorch/pull/204905))
- Support MKLDNN tensors in the native C++ fake tensor mode ([#204906](https://github.com/pytorch/pytorch/pull/204906))
- Dispatch higher-order operators through their fake handlers in the native C++ fake tensor mode ([#204937](https://github.com/pytorch/pytorch/pull/204937))
- Support Python dispatch for TorchBind fake objects in the native C++ fake tensor mode ([#204938](https://github.com/pytorch/pytorch/pull/204938))
- Use live operator profiles in the native C++ fake tensor mode ([#204939](https://github.com/pytorch/pytorch/pull/204939))
- Support nested operator argument and output containers in the native C++ fake tensor mode ([#204940](https://github.com/pytorch/pytorch/pull/204940))
- Support `make_fx` tracing with the native C++ fake tensor mode ([#204946](https://github.com/pytorch/pytorch/pull/204946))
- Support the native C++ fake tensor mode in AOTAutograd, Dynamo, and `torch.export` ([#204979](https://github.com/pytorch/pytorch/pull/204979))
- Add meta implementations for `torch.histogram` and its overloads, so they work with fake tensors, export and symbolic tracing ([#202037](https://github.com/pytorch/pytorch/pull/202037))
### bug fixes
- Fix the `softshrink` forward and backward decompositions so compiled `softshrink` matches eager bitwise, including NaN and signed-zero handling and a symbolic `lambd` ([#200802](https://github.com/pytorch/pytorch/pull/200802))
- Fix the `_transformer_encoder_layer_fwd` meta kernel returning non-contiguous strides for a non-contiguous input, which tripped Inductor's stride assertion (`expected size 64==64, stride 16==1 at dim=1`) or silently read the output with the wrong layout ([#194044](https://github.com/pytorch/pytorch/pull/194044))
- Fix fake/meta `index` and `index_put` handling of index dtypes to match eager: `uint8` indices are now treated as masks (so `torch.compile` of `x[uint8_mask]` graph-breaks instead of failing), and `int8` and other unsupported index dtypes now raise `IndexError` at trace time ([#201374](https://github.com/pytorch/pytorch/pull/201374))
- Fix `torch.library.custom_op(..., device_types=(...))` and `register_kernel` with several device types running the last device's kernel on every device, which made a later per-device `register_kernel` ineffective and made `set_kernel_enabled` on one device disable the others ([#202566](https://github.com/pytorch/pytorch/pull/202566))
- Fix `torch.compile(dynamic=True)` crashing with `Cannot call numel() on tensor with symbolic sizes/strides` for the `out=` variants of `scatter` and `scatter_add` ([#194611](https://github.com/pytorch/pytorch/pull/194611))
- Fix the `_weight_int4pack_mm` meta kernel raising `AttributeError: 'Tensor' object has no attribute 'fake_device'` on plain meta tensors ([#200662](https://github.com/pytorch/pytorch/pull/200662))
- Raise `NotImplementedError` under `torch.compile` for `torch.rand`, `torch.rand_like` and `uniform_` with integer, `bool` or float8 dtypes, as eager does, instead of silently returning values ([#202359](https://github.com/pytorch/pytorch/pull/202359))
- Fix the `multi_margin_loss` decomposition returning shape `[1]` instead of a scalar for a scalar target with `reduction="none"` under `torch.compile` and `torch.export` ([#204638](https://github.com/pytorch/pytorch/pull/204638))
- Fix compiled `native_dropout_backward` rounding differently from eager in low precision by computing the decomposition in higher precision ([#200642](https://github.com/pytorch/pytorch/pull/200642))
- Fix `make_fx` tracing of `run_and_save_rng_state` ignoring an out-of-tree backend's `BackendSelect` registration, which raised `AssertionError: Backend not supported for npu` on Ascend ([#205635](https://github.com/pytorch/pytorch/pull/205635))
- Fix tensors that become symbolic through `resize_` with symbolic sizes or `_make_wrapper_subclass` without strides reporting `storage_offset()` as 0 instead of their real offset ([#199565](https://github.com/pytorch/pytorch/pull/199565))
- Fix `copy.copy` of `OpOverload`, `OpOverloadPacket` and `HigherOrderOperator` objects: it now returns the operator itself, like `copy.deepcopy`, instead of building a new instance; `copy.copy(torch.ops.aten.add)` previously never finished, and FX nodes traced with preserved node meta carried copies of their op that compared unequal to it ([#200954](https://github.com/pytorch/pytorch/pull/200954))
- Fix a use-after-free crash in in-place `squeeze_(dim)` on tensors with symbolic sizes, such as fake tensors under `torch.compile` with dynamic shapes ([#202603](https://github.com/pytorch/pytorch/pull/202603))
- Fix an internal assert (`An unexpected device type was provided xpu`) when tracing ops such as `scaled_dot_product_attention` with fake tensors on `xpu` or `mps` devices in builds without XPU or MPS support ([#203200](https://github.com/pytorch/pytorch/pull/203200))
### performance
- Speed up custom op calls under `FakeTensorMode`, saving about 55-90 us per call, by no longer building a dispatch cache key for ops that can never be cached ([#202552](https://github.com/pytorch/pytorch/pull/202552))
- Speed up FakeTensor dispatch cache hits under dynamic shapes by rebuilding cached outputs with `empty` or `as_strided` instead of recomputing symbolic storage sizes, cutting first-call compile time of a dynamic-shape Qwen3-8B by 12.7% ([#192047](https://github.com/pytorch/pytorch/pull/192047))
### docs
### devs
- `FakeTensorConverter.from_meta_and_device` now raises `AssertionError: expected a plain meta tensor that is not fake; ...` when given a tensor that is already fake (for example a meta tensor created inside an active `FakeTensorMode`); create the meta tensor under `unset_fake_temporarily()` or use the existing fake ([#202699](https://github.com/pytorch/pytorch/pull/202699))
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
