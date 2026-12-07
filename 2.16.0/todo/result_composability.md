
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
### improvements
### bug fixes
- Make the softshrink decompositions match eager bitwise ([#200802](https://github.com/pytorch/pytorch/pull/200802))
- Make _transformer_encoder_layer_fwd meta return a contiguous output ([#194044](https://github.com/pytorch/pytorch/pull/194044))
- Treat uint8, not int8, indices as masks in meta_index_Tensor ([#201374](https://github.com/pytorch/pytorch/pull/201374))
- [bugfix][custom_op] Run each device's own kernel when registering several at once ([#202566](https://github.com/pytorch/pytorch/pull/202566))
### performance
- [FakeTensor] Don't build a cache key for ops that can never be cached ([#202552](https://github.com/pytorch/pytorch/pull/202552))
### docs
### devs
### Untopiced
- Make CUDA median(dim) deterministic among tied values ([#199947](https://github.com/pytorch/pytorch/pull/199947))
- Register rng prim tags with the dispatcher ([#200174](https://github.com/pytorch/pytorch/pull/200174))
- Register fused AdamW Meta kernel for tensor learning rates ([#200362](https://github.com/pytorch/pytorch/pull/200362))
- [Feature Refactoring][decomp] Make log_sigmoid_forward's buffer shape device-agnostic instead of backend-enumerated ([#197530](https://github.com/pytorch/pytorch/pull/197530))
- [CPP FakeTensor] Treat a tensor without a fake device as non-XPU in the int4pack meta kernel ([#200662](https://github.com/pytorch/pytorch/pull/200662))
- Use TORCH_CHECK_VALUE for adaptive_avg_pool2d input validation ([#195550](https://github.com/pytorch/pytorch/pull/195550))
- Fix torch.compile(dynamic=True) crash for scatter/scatter_add out variants ([#194611](https://github.com/pytorch/pytorch/pull/194611))
- [CUDA] Add cuBLASLt scaled grouped GEMM for tensorwise and groupwise FP8 ([#199525](https://github.com/pytorch/pytorch/pull/199525))
- [CUDA] Add Hopper block scaling to cuBLASLt scaled grouped GEMM ([#199527](https://github.com/pytorch/pytorch/pull/199527))
- [CPP FakeTensor] Add CppFakeTensorMode ([#203092](https://github.com/pytorch/pytorch/pull/203092))
- [CPP FakeTensor] Enter and exit the C++ FakeTensorMode ([#203093](https://github.com/pytorch/pytorch/pull/203093))
- [CPP FakeTensor] Make allow_non_fake_inputs settable on CppFakeTensorMode ([#203664](https://github.com/pytorch/pytorch/pull/203664))
- [CPP FakeTensor] Convert real tensors to C++ fakes ([#203666](https://github.com/pytorch/pytorch/pull/203666))
- [CPP FakeTensor] Run ops on C++ fakes through their Meta kernels ([#203853](https://github.com/pytorch/pytorch/pull/203853))
- [CPP FakeTensor] Run ops on sparse C++ fakes through their sparse Meta kernels ([#203957](https://github.com/pytorch/pytorch/pull/203957))
- [CPP FakeTensor] Track Python CIA kernel dictionary mutations ([#204730](https://github.com/pytorch/pytorch/pull/204730))
- [CPP FakeTensor] Run Python decompositions and CompositeImplicitAutograd kernels on C++ fakes ([#204464](https://github.com/pytorch/pytorch/pull/204464))
- [CPP FakeTensor] Run ops on C++ fakes through FakeTensorMode's op_implementations ([#204492](https://github.com/pytorch/pytorch/pull/204492))
- [CPP FakeTensor] Run prim meta implementations on C++ fakes ([#204658](https://github.com/pytorch/pytorch/pull/204658))
- [CPP FakeTensor] Run registered custom fake kernels on C++ fakes ([#204659](https://github.com/pytorch/pytorch/pull/204659))
- [CPP FakeTensor] Apply Python's common-device rules in the C++ fallback ([#204693](https://github.com/pytorch/pytorch/pull/204693))
- [CPP FakeTensor] Convert or reject non-fake inputs in the native fallback ([#204694](https://github.com/pytorch/pytorch/pull/204694))
- [CPP FakeTensor] Route data access through fake detach handling ([#204897](https://github.com/pytorch/pytorch/pull/204897))
- [CPP FakeTensor] Move the fake fallback into libtorch_python ([#205161](https://github.com/pytorch/pytorch/pull/205161))
- [CPP FakeTensor] Use native symbolic binary fast paths ([#204903](https://github.com/pytorch/pytorch/pull/204903))
- [XPU] Enable _flash_attention_forward/_flash_attention_backward ([#181559](https://github.com/pytorch/pytorch/pull/181559))
- [sdpa] Add grad_logsumexp input to _flash_attention_backward ([#206398](https://github.com/pytorch/pytorch/pull/206398))
### not user facing
- [ATen]: complex type support for arange method ([#194890](https://github.com/pytorch/pytorch/pull/194890))
- [1/2][Test] Make test_fake_tensor.py device-agnostic and enable it on XPU ([#195015](https://github.com/pytorch/pytorch/pull/195015))
- [prims] Normalize FFT outputs to their declared layouts ([#200679](https://github.com/pytorch/pytorch/pull/200679))
- [XPU] Enable fp8 blockwise scaling with e8m0fnu scale dtype ([#195565](https://github.com/pytorch/pytorch/pull/195565))
- Fix UT failures introduced by the previous commit pin update ([#200708](https://github.com/pytorch/pytorch/pull/200708))
- C++ meta kernel for add.Tensor ([#198796](https://github.com/pytorch/pytorch/pull/198796))
- C++ meta kernel for sub.Tensor ([#198797](https://github.com/pytorch/pytorch/pull/198797))
- C++ meta kernel for mul.Tensor ([#198798](https://github.com/pytorch/pytorch/pull/198798))
- C++ meta kernel for div.Tensor ([#198799](https://github.com/pytorch/pytorch/pull/198799))
- C++ meta kernel for alias ([#198800](https://github.com/pytorch/pytorch/pull/198800))
- C++ meta kernel for add_.Tensor ([#198929](https://github.com/pytorch/pytorch/pull/198929))
- C++ meta kernel for bitwise_and.Tensor ([#198930](https://github.com/pytorch/pytorch/pull/198930))
- C++ meta kernel for le.Tensor ([#198931](https://github.com/pytorch/pytorch/pull/198931))
- C++ meta kernel for le.Scalar ([#198932](https://github.com/pytorch/pytorch/pull/198932))
- C++ meta kernel for eq.Tensor ([#198933](https://github.com/pytorch/pytorch/pull/198933))
- C++ meta kernel for ne.Scalar ([#198934](https://github.com/pytorch/pytorch/pull/198934))
- [compile] fix rand, uniform for unsupported dtypes ([#202359](https://github.com/pytorch/pytorch/pull/202359))
- [mtia_runtime][fft] accept half and bfloat16 fft inputs on mtia (#201221) ([#201221](https://github.com/pytorch/pytorch/pull/201221))
- [refs] Preserve the requested iSTFT inverse length ([#202148](https://github.com/pytorch/pytorch/pull/202148))
- F.quantize_tensor cute kernel: make block size generic ([#203460](https://github.com/pytorch/pytorch/pull/203460))
- [CPP FakeTensor] Refactor fake dispatch tables and shared predicates ([#204245](https://github.com/pytorch/pytorch/pull/204245))
- [CPP FakeTensor] Record the ops Python decomposes under static shapes in the fake dispatch tables ([#203953](https://github.com/pytorch/pytorch/pull/203953))
- [PyTorch][bugfix] Preserve target shape in unreduced `multi_margin_loss` ([#204638](https://github.com/pytorch/pytorch/pull/204638))
- [decomp] add `aten._trilinear` decomposition ([#202958](https://github.com/pytorch/pytorch/pull/202958))
- [Bugfix] Upcast aten.native_dropout_backward ([#200642](https://github.com/pytorch/pytorch/pull/200642))
- Fix run_and_save_rng_state's ProxyTorchDispatchMode impl to respect backend registrations ([#205635](https://github.com/pytorch/pytorch/pull/205635))
### security
