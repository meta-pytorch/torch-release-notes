
# Release notes worksheet: dynamo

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

## dynamo
### bc breaking
- `torch.compile` no longer traces three-argument `type(name, bases, namespace)` ([#199605](https://github.com/pytorch/pytorch/pull/199605))

  Dynamo used to create the class once at trace time and reuse it on every call. Now a frame making such a call, even from an inlined function, runs eagerly, and `fullgraph=True` raises `torch._dynamo.exc.Unsupported: Dynamic class creation with type`. Create the class outside the compiled function, or, without `fullgraph=True`, in a `torch.compiler.disable` helper.

  Version 2.15:
  ```python
  >>> def f(x):
  ...     C = type("C", (), {"k": 2})
  ...     return x * C.k
  >>> torch.compile(f, fullgraph=True, backend="eager")(torch.ones(2))
  tensor([2., 2.])
  ```

  Version 2.16:
  ```python
  >>> torch.compile(f, fullgraph=True, backend="eager")(torch.ones(2))
  torch._dynamo.exc.Unsupported: Dynamic class creation with type
  ```
- `torch.compiler.precompile.capture()` now uses `DynamoTracer` by default instead of `MakeFxTracer` ([#198217](https://github.com/pytorch/pytorch/pull/198217))

  A default capture now records many calls, keyword arguments and graph breaks, but `load()` must import `fn`, so an artifact captured from a lambda or a function in the capturing script raises `PrecompileError` in a fresh process. Define `fn` in an importable module, or pass `tracer=MakeFxTracer()` to keep the 2.15 behavior. `torch.compiler.precompile` is a prototype API.

  Version 2.15:
  ```python
  with capture(lambda m, x: m(x), artifact_path="m.py", cache_path="m.cache") as cap:
      cap(model, x)
  # in a fresh process: works
  f = torch.compiler.precompile.load("m.py", "m.cache")
  ```

  Version 2.16:
  ```python
  f = torch.compiler.precompile.load("m.py", "m.cache")
  # torch.compiler.PrecompileError: precompile: this artifact was captured from a function defined in the capturing script's __main__ module, ...

  # Keep the 2.15 behavior:
  from torch.compiler.precompile import MakeFxTracer
  with capture(lambda m, x: m(x), artifact_path="m.py", cache_path="m.cache", tracer=MakeFxTracer()) as cap:
      cap(model, x)
  ```
### deprecation
### new features
- Extend the prototype `torch.compiler.precompile`: `DynamoTracer` captures graph breaks, recompiled variants and keyword arguments across calls, with `save()` checkpoints and a `summary()` coverage report. `no_compilation()` makes any compilation or autotuning in a serving process raise `PrecompileError`, and `load(..., allow_serve_time_compiles=True)` compiles calls the artifact does not cover ([#198138](https://github.com/pytorch/pytorch/pull/198138), [#198227](https://github.com/pytorch/pytorch/pull/198227), [#198942](https://github.com/pytorch/pytorch/pull/198942), [#200835](https://github.com/pytorch/pytorch/pull/200835))
### improvements
- Capture more models with `torch.compiler.precompile`, including graph breaks in callees, `exec`-generated code, `autograd.Function`, custom ops and DDP; run misses in eager-fallback frames eagerly; accept `mode=`/`options=` in `capture()` ([#198523](https://github.com/pytorch/pytorch/pull/198523), [#198777](https://github.com/pytorch/pytorch/pull/198777), [#198778](https://github.com/pytorch/pytorch/pull/198778), [#198779](https://github.com/pytorch/pytorch/pull/198779), [#198780](https://github.com/pytorch/pytorch/pull/198780), [#198810](https://github.com/pytorch/pytorch/pull/198810), [#200821](https://github.com/pytorch/pytorch/pull/200821), [#198781](https://github.com/pytorch/pytorch/pull/198781), [#198782](https://github.com/pytorch/pytorch/pull/198782), [#198783](https://github.com/pytorch/pytorch/pull/198783), [#198785](https://github.com/pytorch/pytorch/pull/198785), [#198786](https://github.com/pytorch/pytorch/pull/198786), [#198787](https://github.com/pytorch/pytorch/pull/198787), [#199152](https://github.com/pytorch/pytorch/pull/199152), [#200836](https://github.com/pytorch/pytorch/pull/200836), [#201319](https://github.com/pytorch/pytorch/pull/201319), [#201315](https://github.com/pytorch/pytorch/pull/201315), [#201314](https://github.com/pytorch/pytorch/pull/201314), [#201940](https://github.com/pytorch/pytorch/pull/201940))
- Ship compiled and user Triton kernels with their autotuning results in precompile artifacts, warn at capture about custom ops a fresh process may not register, make capture errors consistent across tracers, and type `Capture` calls ([#198953](https://github.com/pytorch/pytorch/pull/198953), [#198789](https://github.com/pytorch/pytorch/pull/198789), [#199153](https://github.com/pytorch/pytorch/pull/199153), [#199154](https://github.com/pytorch/pytorch/pull/199154), [#201003](https://github.com/pytorch/pytorch/pull/201003), [#201000](https://github.com/pytorch/pytorch/pull/201000), [#202259](https://github.com/pytorch/pytorch/pull/202259), [#198423](https://github.com/pytorch/pytorch/pull/198423), [#198529](https://github.com/pytorch/pytorch/pull/198529))
- Load compile packages (precompile, `aot_compile`, `caching_precompile`) on GPUs with the same architecture, not only the same name ([#204527](https://github.com/pytorch/pytorch/pull/204527))
- Support most `bytearray` methods and `complex` subclasses in compiled regions ([#199675](https://github.com/pytorch/pytorch/pull/199675), [#199810](https://github.com/pytorch/pytorch/pull/199810), [#199685](https://github.com/pytorch/pytorch/pull/199685), [#201363](https://github.com/pytorch/pytorch/pull/201363), [#200612](https://github.com/pytorch/pytorch/pull/200612), [#201965](https://github.com/pytorch/pytorch/pull/201965), [#201966](https://github.com/pytorch/pytorch/pull/201966), [#205462](https://github.com/pytorch/pytorch/pull/205462), [#204844](https://github.com/pytorch/pytorch/pull/204844), [#205200](https://github.com/pytorch/pytorch/pull/205200), [#205821](https://github.com/pytorch/pytorch/pull/205821), [#205781](https://github.com/pytorch/pytorch/pull/205781), [#200309](https://github.com/pytorch/pytorch/pull/200309), [#205394](https://github.com/pytorch/pytorch/pull/205394), [#205779](https://github.com/pytorch/pytorch/pull/205779), [#201964](https://github.com/pytorch/pytorch/pull/201964), [#205004](https://github.com/pytorch/pytorch/pull/205004), [#205003](https://github.com/pytorch/pytorch/pull/205003), [#201350](https://github.com/pytorch/pytorch/pull/201350), [#205726](https://github.com/pytorch/pytorch/pull/205726))
- Trace more builtins and object-model features, such as `mappingproxy`, `Class.mro()`, unbound builtin methods, `singledispatch`, `datetime` and function attributes ([#196902](https://github.com/pytorch/pytorch/pull/196902), [#196863](https://github.com/pytorch/pytorch/pull/196863), [#197056](https://github.com/pytorch/pytorch/pull/197056), [#206768](https://github.com/pytorch/pytorch/pull/206768), [#205738](https://github.com/pytorch/pytorch/pull/205738), [#205728](https://github.com/pytorch/pytorch/pull/205728), [#202839](https://github.com/pytorch/pytorch/pull/202839), [#203088](https://github.com/pytorch/pytorch/pull/203088), [#205517](https://github.com/pytorch/pytorch/pull/205517), [#204199](https://github.com/pytorch/pytorch/pull/204199), [#203086](https://github.com/pytorch/pytorch/pull/203086), [#205880](https://github.com/pytorch/pytorch/pull/205880), [#199880](https://github.com/pytorch/pytorch/pull/199880), [#202277](https://github.com/pytorch/pytorch/pull/202277), [#202279](https://github.com/pytorch/pytorch/pull/202279), [#202284](https://github.com/pytorch/pytorch/pull/202284), [#199787](https://github.com/pytorch/pytorch/pull/199787), [#202837](https://github.com/pytorch/pytorch/pull/202837), [#202838](https://github.com/pytorch/pytorch/pull/202838), [#199999](https://github.com/pytorch/pytorch/pull/199999))
- Support `hasattr`, hashing and `issubclass` on `autograd.Function` classes, and `ctx.set_output_grad_dtype` and `ctx.needs_input_grad` in compiled ones ([#196058](https://github.com/pytorch/pytorch/pull/196058), [#200311](https://github.com/pytorch/pytorch/pull/200311), [#202283](https://github.com/pytorch/pytorch/pull/202283))
- Avoid recompiles and graph breaks from integer arithmetic on inputs, dynamic slices, `mappingproxy` reads after dict mutation, and symbolic bools passed to ops such as `F.scaled_dot_product_attention` ([#198992](https://github.com/pytorch/pytorch/pull/198992), [#198988](https://github.com/pytorch/pytorch/pull/198988), [#203643](https://github.com/pytorch/pytorch/pull/203643), [#202378](https://github.com/pytorch/pytorch/pull/202378), [#206338](https://github.com/pytorch/pytorch/pull/206338), [#206124](https://github.com/pytorch/pytorch/pull/206124))
- Let `scan` bodies take aliased inputs that are not mutated, and honor activation checkpointing and SAC policies inside them ([#199688](https://github.com/pytorch/pytorch/pull/199688), [#203334](https://github.com/pytorch/pytorch/pull/203334), [#203534](https://github.com/pytorch/pytorch/pull/203534))
  <!-- REVIEW: #203334/#203534 change what scan bodies save, and some SAC tags/context_fns now raise; BC note? -->
- Explain more recompile reasons: tensor-subclass metadata, tuple-iterator length, and dict keys added after tracing ([#201776](https://github.com/pytorch/pytorch/pull/201776), [#201573](https://github.com/pytorch/pytorch/pull/201573), [#206307](https://github.com/pytorch/pytorch/pull/206307))
- Let out-of-tree accelerators customize attention fusion, TF32 matmul policy, capturable optimizers, CUDA Graph Trees and Triton `TensorDescriptor` factories ([#197882](https://github.com/pytorch/pytorch/pull/197882), [#196556](https://github.com/pytorch/pytorch/pull/196556), [#200484](https://github.com/pytorch/pytorch/pull/200484), [#194598](https://github.com/pytorch/pytorch/pull/194598), [#193971](https://github.com/pytorch/pytorch/pull/193971))
- Raise for an event recorded on a stream with a graph-input mutation only if the event escapes the compiled region ([#195573](https://github.com/pytorch/pytorch/pull/195573))
- Name `TORCH_TRACE` logs by `RANK` under torchelastic before `torch.distributed` initializes ([#202299](https://github.com/pytorch/pytorch/pull/202299))
### bug fixes
- Fix stale graphs from missing guards on dict truthiness, shadowed submodules, reused hook addresses, subclass methods, rebound code, new dict keys, constants and `caching_precompile` globals ([#202374](https://github.com/pytorch/pytorch/pull/202374), [#199212](https://github.com/pytorch/pytorch/pull/199212), [#202143](https://github.com/pytorch/pytorch/pull/202143), [#202891](https://github.com/pytorch/pytorch/pull/202891), [#198124](https://github.com/pytorch/pytorch/pull/198124), [#200472](https://github.com/pytorch/pytorch/pull/200472), [#201414](https://github.com/pytorch/pytorch/pull/201414), [#202154](https://github.com/pytorch/pytorch/pull/202154), [#204692](https://github.com/pytorch/pytorch/pull/204692), [#204502](https://github.com/pytorch/pytorch/pull/204502))
- Fix wrong branches for non-constant truthiness, `Tensor`/`SymInt` comparisons with `IntEnum` members, and `hasattr` on subclass methods ([#202375](https://github.com/pytorch/pytorch/pull/202375), [#204573](https://github.com/pytorch/pytorch/pull/204573), [#203394](https://github.com/pytorch/pytorch/pull/203394))
- Fix `TorchFunctionMode` support: `has_torch_function*`, `handle_torch_function`, and modes applied twice ([#196053](https://github.com/pytorch/pytorch/pull/196053), [#196055](https://github.com/pytorch/pytorch/pull/196055), [#196056](https://github.com/pytorch/pytorch/pull/196056))
- Match eager Python results for `functools.wraps`, container subclasses, `deque`, `copy`, `itertools`, `dict` and `OrderedDict`, `repr()`, class keywords such as `metaclass=`, and NumPy `quantile` ([#201518](https://github.com/pytorch/pytorch/pull/201518), [#199358](https://github.com/pytorch/pytorch/pull/199358), [#200528](https://github.com/pytorch/pytorch/pull/200528), [#198857](https://github.com/pytorch/pytorch/pull/198857), [#199881](https://github.com/pytorch/pytorch/pull/199881), [#203085](https://github.com/pytorch/pytorch/pull/203085), [#202136](https://github.com/pytorch/pytorch/pull/202136), [#201609](https://github.com/pytorch/pytorch/pull/201609), [#201180](https://github.com/pytorch/pytorch/pull/201180), [#202221](https://github.com/pytorch/pytorch/pull/202221), [#203426](https://github.com/pytorch/pytorch/pull/203426), [#205725](https://github.com/pytorch/pytorch/pull/205725), [#205729](https://github.com/pytorch/pytorch/pull/205729), [#205737](https://github.com/pytorch/pytorch/pull/205737), [#202285](https://github.com/pytorch/pytorch/pull/202285), [#202276](https://github.com/pytorch/pytorch/pull/202276), [#201608](https://github.com/pytorch/pytorch/pull/201608), [#200557](https://github.com/pytorch/pytorch/pull/200557), [#200601](https://github.com/pytorch/pytorch/pull/200601), [#204052](https://github.com/pytorch/pytorch/pull/204052), [#200529](https://github.com/pytorch/pytorch/pull/200529), [#200001](https://github.com/pytorch/pytorch/pull/200001), [#200003](https://github.com/pytorch/pytorch/pull/200003), [#205724](https://github.com/pytorch/pytorch/pull/205724), [#202150](https://github.com/pytorch/pytorch/pull/202150))
  <!-- REVIEW: #205724 not reproduced: class definitions in compiled code still raise `Invalid call to __build_class__` on 2.15 and 2.16; which code reaches it? -->
- Raise eager's exceptions instead of graph breaking or crashing on invalid builtin calls such as `int(x, base)`, `range(0, 1, 0)`, `setattr` on read-only attributes, or `C(42)` without `__init__` ([#203147](https://github.com/pytorch/pytorch/pull/203147), [#203084](https://github.com/pytorch/pytorch/pull/203084), [#203515](https://github.com/pytorch/pytorch/pull/203515), [#205719](https://github.com/pytorch/pytorch/pull/205719), [#205739](https://github.com/pytorch/pytorch/pull/205739), [#205992](https://github.com/pytorch/pytorch/pull/205992), [#205505](https://github.com/pytorch/pytorch/pull/205505), [#199247](https://github.com/pytorch/pytorch/pull/199247), [#195626](https://github.com/pytorch/pytorch/pull/195626), [#204489](https://github.com/pytorch/pytorch/pull/204489), [#193844](https://github.com/pytorch/pytorch/pull/193844), [#201925](https://github.com/pytorch/pytorch/pull/201925), [#205721](https://github.com/pytorch/pytorch/pull/205721))
- Fix `torch.full` with a tensor `fill_value`: wrong inferred dtype, and accepting tensors eager rejects ([#199433](https://github.com/pytorch/pytorch/pull/199433), [#200766](https://github.com/pytorch/pytorch/pull/200766))
- Fix crashes with `Enum`, `lru_cache`, generators, symbolic `__bool__`, new `nn.Parameter`s, long functions, `out=` keywords, `bool(compiled_model)` and `aot_compile` ([#199043](https://github.com/pytorch/pytorch/pull/199043), [#200361](https://github.com/pytorch/pytorch/pull/200361), [#199950](https://github.com/pytorch/pytorch/pull/199950), [#198103](https://github.com/pytorch/pytorch/pull/198103), [#201070](https://github.com/pytorch/pytorch/pull/201070), [#201565](https://github.com/pytorch/pytorch/pull/201565), [#202286](https://github.com/pytorch/pytorch/pull/202286), [#203642](https://github.com/pytorch/pytorch/pull/203642), [#203507](https://github.com/pytorch/pytorch/pull/203507), [#205696](https://github.com/pytorch/pytorch/pull/205696), [#205727](https://github.com/pytorch/pytorch/pull/205727), [#204231](https://github.com/pytorch/pytorch/pull/204231), [#202287](https://github.com/pytorch/pytorch/pull/202287), [#202376](https://github.com/pytorch/pytorch/pull/202376), [#205173](https://github.com/pytorch/pytorch/pull/205173), [#204639](https://github.com/pytorch/pytorch/pull/204639), [#199342](https://github.com/pytorch/pytorch/pull/199342), [#199599](https://github.com/pytorch/pytorch/pull/199599), [#204124](https://github.com/pytorch/pytorch/pull/204124), [#196323](https://github.com/pytorch/pytorch/pull/196323))
- Fix resuming after graph breaks on Python 3.13 and 3.14 ([#206341](https://github.com/pytorch/pytorch/pull/206341), [#204236](https://github.com/pytorch/pytorch/pull/204236))
- Fix streams and devices: `synchronize(None)` crashes, `torch.cuda.synchronize()` using device 0, out-of-tree `current_stream()`, wrong-device streams, stream subclasses and stale stream objects ([#200556](https://github.com/pytorch/pytorch/pull/200556), [#192970](https://github.com/pytorch/pytorch/pull/192970), [#201619](https://github.com/pytorch/pytorch/pull/201619), [#188406](https://github.com/pytorch/pytorch/pull/188406), [#197384](https://github.com/pytorch/pytorch/pull/197384), [#199407](https://github.com/pytorch/pytorch/pull/199407))
  <!-- REVIEW: #199407 names no user-visible symptom; confirm or move to not user facing. -->
- Fix `config.patch()` leaving unset keys overridden and Dynamo overwriting `torch._inductor.config.deterministic` ([#205211](https://github.com/pytorch/pytorch/pull/205211), [#198572](https://github.com/pytorch/pytorch/pull/198572))
- Fix memory leaks that kept tensors and tracing state alive after compilation, including nested `torch.compile` ([#205098](https://github.com/pytorch/pytorch/pull/205098), [#200970](https://github.com/pytorch/pytorch/pull/200970))
- Fix wrong gradients from a dropped custom `jvp` of an `autograd.Function` and from compiled autograd with `None` gradients ([#193277](https://github.com/pytorch/pytorch/pull/193277), [#201427](https://github.com/pytorch/pytorch/pull/201427))
- Fix `torch.compiler.is_compiling()` and `is_exporting()` returning `True` in every thread, and guard-evaluation races and crashes ([#202198](https://github.com/pytorch/pytorch/pull/202198), [#199820](https://github.com/pytorch/pytorch/pull/199820), [#201685](https://github.com/pytorch/pytorch/pull/201685))
- Fix wrong source locations in graph-break messages and spurious warnings ([#199827](https://github.com/pytorch/pytorch/pull/199827), [#199357](https://github.com/pytorch/pytorch/pull/199357), [#203206](https://github.com/pytorch/pytorch/pull/203206), [#202949](https://github.com/pytorch/pytorch/pull/202949))
- Run `weakref.finalize` registry calls eagerly; under `fullgraph=True` they now raise `Unsupported` ([#202149](https://github.com/pytorch/pytorch/pull/202149))
  <!-- REVIEW: fullgraph=True now rejects weakref.finalize methods that used to trace; BC note? (not run) -->
- Fix precompile artifacts breaking other threads, failing to capture or load (custom ops, graph breaks), missing frames, and never recording CUDA graphs ([#198557](https://github.com/pytorch/pytorch/pull/198557), [#202258](https://github.com/pytorch/pytorch/pull/202258), [#206374](https://github.com/pytorch/pytorch/pull/206374), [#200823](https://github.com/pytorch/pytorch/pull/200823), [#200832](https://github.com/pytorch/pytorch/pull/200832), [#202255](https://github.com/pytorch/pytorch/pull/202255), [#202257](https://github.com/pytorch/pytorch/pull/202257), [#204619](https://github.com/pytorch/pytorch/pull/204619))
  <!-- REVIEW: after #204619, serving loops that keep outputs must clone them or call cudagraph_mark_step_begin(); BC note? -->
- Fix tracing hanging under a fake default process group ([#202253](https://github.com/pytorch/pytorch/pull/202253))
- Fix wrong results, crashes and recompiles with experimental `nested_graph_breaks=True` ([#199218](https://github.com/pytorch/pytorch/pull/199218), [#199603](https://github.com/pytorch/pytorch/pull/199603), [#199600](https://github.com/pytorch/pytorch/pull/199600), [#202155](https://github.com/pytorch/pytorch/pull/202155), [#202153](https://github.com/pytorch/pytorch/pull/202153), [#200437](https://github.com/pytorch/pytorch/pull/200437))
- Fix `torch.compiler.nested_compile_region` reusing one compiled region inside and outside `torch.autocast`, which gave wrong dtypes and gradients ([#207152](https://github.com/pytorch/pytorch/pull/207152))
### performance
- Speed up tracing of Python-heavy code by 1.4x to 1.7x ([#204142](https://github.com/pytorch/pytorch/pull/204142), [#204143](https://github.com/pytorch/pytorch/pull/204143), [#204144](https://github.com/pytorch/pytorch/pull/204144), [#204145](https://github.com/pytorch/pytorch/pull/204145), [#204146](https://github.com/pytorch/pytorch/pull/204146), [#204148](https://github.com/pytorch/pytorch/pull/204148), [#204150](https://github.com/pytorch/pytorch/pull/204150), [#199935](https://github.com/pytorch/pytorch/pull/199935))
- Reduce per-call overhead of guards, stream loading and backend lookup ([#199169](https://github.com/pytorch/pytorch/pull/199169), [#198264](https://github.com/pytorch/pytorch/pull/198264), [#200299](https://github.com/pytorch/pytorch/pull/200299), [#200300](https://github.com/pytorch/pytorch/pull/200300), [#198673](https://github.com/pytorch/pytorch/pull/198673))
### docs
- Document fine-grained tracing APIs and precompile serving misses, and remove an obsolete variable from the FAQ ([#198297](https://github.com/pytorch/pytorch/pull/198297), [#206178](https://github.com/pytorch/pytorch/pull/206178), [#201022](https://github.com/pytorch/pytorch/pull/201022))
### devs
### not user facing
- [dynamo] Move descriptor VTs to variables/descriptors.py ([#202268](https://github.com/pytorch/pytorch/pull/202268))
- [dynamo] Return the descriptor itself for obj=None in tp_descr_get_impl ([#202836](https://github.com/pytorch/pytorch/pull/202836))
- [dynamo] Give WrapperUserFunctionVariable its own slot table ([#202280](https://github.com/pytorch/pytorch/pull/202280))
- [dynamo] Move function slots off BaseUserFunctionVariable ([#199532](https://github.com/pytorch/pytorch/pull/199532))
- [dynamo] Remove ObjectVariable; base VariableTracker represents object ([#203386](https://github.com/pytorch/pytorch/pull/203386))
- [dynamo] Route member/property descriptor writes through store_attr_mutation ([#202282](https://github.com/pytorch/pytorch/pull/202282))
- Add python_type method for ConstDictVariable and DefaultDictVariable ([#203425](https://github.com/pytorch/pytorch/pull/203425))
- [dynamo] Pass print HOP format strings as graph inputs ([#201483](https://github.com/pytorch/pytorch/pull/201483))
- [dynamo] Check constant values with is_constant_none / is_constant_match ([#204326](https://github.com/pytorch/pytorch/pull/204326))
- [dynamo] Add per-type ConstantVariable subclasses ([#204327](https://github.com/pytorch/pytorch/pull/204327))
- [dynamo] Split UserDefinedConstantVariable per builtin base ([#204328](https://github.com/pytorch/pytorch/pull/204328))
- [dynamo] Move constant slots and methods onto the per-type ConstantVariables ([#204329](https://github.com/pytorch/pytorch/pull/204329))
- [dynamo] Model int, float, complex and bool as BuiltinTypeVariables ([#203087](https://github.com/pytorch/pytorch/pull/203087))
- [dynamo] Model tuple, set and frozenset as BuiltinTypeVariables ([#202840](https://github.com/pytorch/pytorch/pull/202840))
- [dynamo] Use CPython-style arg checks for builtin arity errors ([#205749](https://github.com/pytorch/pytorch/pull/205749))
- [CPP FakeTensor] Check for a fake device where one is required ([#200661](https://github.com/pytorch/pytorch/pull/200661))
- [dynamo] Render a PrecompileSession as an artifact behind the coverage and guard gates ([#198216](https://github.com/pytorch/pytorch/pull/198216))
- [dynamo] Walk only code constants when resolving a code object's source ([#198528](https://github.com/pytorch/pytorch/pull/198528))
- [precompile] Address review cleanups from the PrecompileSession render PR ([#199883](https://github.com/pytorch/pytorch/pull/199883))
- Fix `assertMultiLineEqual` & `assertSequenceEqual` in dynamo `TestCase` ([#200295](https://github.com/pytorch/pytorch/pull/200295))
- [precompile] Address review cleanups on PrecompileSession ([#199065](https://github.com/pytorch/pytorch/pull/199065))
- [ATen] Add torch.__config__._cxx_compiler() ([#200715](https://github.com/pytorch/pytorch/pull/200715))
- [dynamo] Skip TorchScript list-copying test under Dynamo ([#199604](https://github.com/pytorch/pytorch/pull/199604))
- [dynamo] Preserve linear cross entropy dispatch coverage under compile ([#199601](https://github.com/pytorch/pytorch/pull/199601))
- [dynamo] Pin guess_tangent_strides_as_outputs in set_output_grad_dtype tests ([#201096](https://github.com/pytorch/pytorch/pull/201096))
- [dynamo] Run unreachable-frame precompile test with nested graph breaks disabled ([#200678](https://github.com/pytorch/pytorch/pull/200678))
- [dynamo] Skip linalg.inv repro tests when PyTorch is built without LAPACK ([#200000](https://github.com/pytorch/pytorch/pull/200000))
- [dynamo] Port CPython's test_reprlib.py to the Dynamo CPython test suite ([#200002](https://github.com/pytorch/pytorch/pull/200002))
- [dynamo] Fix ActivationCheckpointingViaTags test_pattern_matcher with a fresh Inductor cache ([#193187](https://github.com/pytorch/pytorch/pull/193187))
- [Testcase Refactoring] Classify function tests by hardware ([#193120](https://github.com/pytorch/pytorch/pull/193120))
- [dynamo] Compile before reseeding in test_random_float_draws_inductor ([#202224](https://github.com/pytorch/pytorch/pull/202224))
- [dynamo] Remove dead guard in BaseListVariable.as_proxy ([#202015](https://github.com/pytorch/pytorch/pull/202015))
- [dynamo] Route simple VT construction through builders ([#199828](https://github.com/pytorch/pytorch/pull/199828))
- [dynamo] Build callable VariableTrackers through builders ([#199829](https://github.com/pytorch/pytorch/pull/199829))
- [dynamo] Expand sourceless VariableTracker classification ([#199830](https://github.com/pytorch/pytorch/pull/199830))
- [dynamo] Route module and class values through builders ([#199831](https://github.com/pytorch/pytorch/pull/199831))
- [dynamo] Route internal callables through builders ([#199832](https://github.com/pytorch/pytorch/pull/199832))
- [dynamo] Centralize specialized VariableTracker construction ([#200473](https://github.com/pytorch/pytorch/pull/200473))
- [dynamo] Enforce builder and factory paths for VT construction ([#200474](https://github.com/pytorch/pytorch/pull/200474))
- [precompile] Hoist the DynamoTracer uncached-options list to a module constant ([#202814](https://github.com/pytorch/pytorch/pull/202814))
- [CPP FakeTensor] Give C++ fakes a real pytype in tensor guards ([#200129](https://github.com/pytorch/pytorch/pull/200129))
- [dynamo] Import FakeStore from torch.distributed._backends.fake in after_aot ([#203096](https://github.com/pytorch/pytorch/pull/203096))
- [dynamo] Add regression test for iter() on a partially consumed reversed iterator ([#202062](https://github.com/pytorch/pytorch/pull/202062))
- [CPP FakeTensor] Represent C++ fake Parameters as Tensors with the Parameter marker ([#200144](https://github.com/pytorch/pytorch/pull/200144))
- [dynamo] Split synchronize out of test_torch_get_device_module (#203047) ([#203047](https://github.com/pytorch/pytorch/pull/203047))
- [dynamo] Rename VariableTracker.hash_impl to tp_hash_impl ([#202613](https://github.com/pytorch/pytorch/pull/202613))
- Add a user-kernel HOP registry and register Triton with it ([#203473](https://github.com/pytorch/pytorch/pull/203473))
- [CPP FakeTensor] Record the real tensor's dispatch keys on C++ fakes ([#203091](https://github.com/pytorch/pytorch/pull/203091))
- [dynamo] Guard OrderedDict linked order natively ([#203342](https://github.com/pytorch/pytorch/pull/203342))
- [dynamo] Keep installed precompile fixtures NGB-off ([#202147](https://github.com/pytorch/pytorch/pull/202147))
- [dynamo] Disable nested graph breaks for the wrapper-copy test ([#202152](https://github.com/pytorch/pytorch/pull/202152))
- [dynamo] Disable NGB in incompatible test fixtures ([#202616](https://github.com/pytorch/pytorch/pull/202616))
- [FakeTensor] Centralize Python fake metadata access ([#204302](https://github.com/pytorch/pytorch/pull/204302))
- [AI Codemod][DevmateAiInfraStaleJkCleanup] pytorch/compiler:unspecialize_float_killswitch ([#204503](https://github.com/pytorch/pytorch/pull/204503))
- [dynamo] Reduce nested graph break overhead in test helpers ([#204863](https://github.com/pytorch/pytorch/pull/204863))
- [dynamo] Migrate remaining NumpyNdarrayVariable attrs to tp_getset ([#195477](https://github.com/pytorch/pytorch/pull/195477))
- [dynamo] Skip BytesWarning tests in CPython test_bytes ([#205358](https://github.com/pytorch/pytorch/pull/205358))
- CuTeDSL user-kernel HOPs and their side table, registered as a user-kernel DSL ([#203538](https://github.com/pytorch/pytorch/pull/203538))
- [dynamo] Mark the slowest CPython tests as @slowTest ([#205568](https://github.com/pytorch/pytorch/pull/205568))
- [dynamo] Move the inlined-source checksum check onto SourceInfo ([#206133](https://github.com/pytorch/pytorch/pull/206133))
- [dynamo] Factor resume-function installation out of CompilePackage.install ([#206134](https://github.com/pytorch/pytorch/pull/206134))
- [dynamo] Factor builtins-dict seeding out of CompilePackage.install ([#206135](https://github.com/pytorch/pytorch/pull/206135))
- [dynamo] Factor unnamed-scope binding out of CompilePackage.install ([#206136](https://github.com/pytorch/pytorch/pull/206136))
- [dynamo] Share DiskDynamoStore's entry-directory path join ([#206137](https://github.com/pytorch/pytorch/pull/206137))
- [dynamo] Move the bypassed-entry reset onto _DynamoCodeCacheEntry ([#206154](https://github.com/pytorch/pytorch/pull/206154))
- [dynamo] Factor backend installation out of CompilePackage.install ([#206155](https://github.com/pytorch/pytorch/pull/206155))
- [dynamo] Factor per-guarded-code installation out of CompilePackage.install ([#206156](https://github.com/pytorch/pytorch/pull/206156))
- [dynamo] Simplify PrecompileContext.create_cache_entries' failure logging ([#206157](https://github.com/pytorch/pytorch/pull/206157))
- [dynamo] Flatten DiskDynamoCache.load into early returns ([#206158](https://github.com/pytorch/pytorch/pull/206158))
- [dynamo] Flatten _lookup_code's code_source walk ([#206197](https://github.com/pytorch/pytorch/pull/206197))
- [dynamo] PrecompileCacheEntry.from_cache_entry never returns None ([#206198](https://github.com/pytorch/pytorch/pull/206198))
- [dynamo] Build the cache entry once in DynamoStore.save_package ([#206199](https://github.com/pytorch/pytorch/pull/206199))
- [dynamo] Factor import-alias installation out of CompilePackage.install ([#206200](https://github.com/pytorch/pytorch/pull/206200))
- [dynamo] Drop redundant locals and super() calls in DiskDynamoStore/DiskDynamoCache ([#206201](https://github.com/pytorch/pytorch/pull/206201))
- [dynamo] Make _compile_frame_context a generator context manager ([#206406](https://github.com/pytorch/pytorch/pull/206406))
- [dynamo] Flatten SystemInfo.current's device loop ([#206407](https://github.com/pytorch/pytorch/pull/206407))
- [dynamo] Flatten the missing-backend branch in PrecompileCacheEntry.from_cache_entry ([#206408](https://github.com/pytorch/pytorch/pull/206408))
- [dynamo] Look up PrecompileContext artifacts once in edit_artifact ([#206409](https://github.com/pytorch/pytorch/pull/206409))
- [dynamo] Call path_prefix() once in DiskDynamoStore.clear ([#206410](https://github.com/pytorch/pytorch/pull/206410))
- [CUDAGraph trees] Generalize cudagraph trees UTs ([#205842](https://github.com/pytorch/pytorch/pull/205842))
- [dynamo] Drop _Missing's duplicate __str__ ([#206490](https://github.com/pytorch/pytorch/pull/206490))
- [dynamo] Hash CompilePackage.source_id_from_fn through _hash_source ([#206491](https://github.com/pytorch/pytorch/pull/206491))
- [dynamo] Bind CompilePackage.install's target code in one expression ([#206492](https://github.com/pytorch/pytorch/pull/206492))
- [dynamo] Look up InMemoryDynamoStore entries once in read ([#206493](https://github.com/pytorch/pytorch/pull/206493))
- [dynamo] Refresh PrecompileContext's stale docs ([#206494](https://github.com/pytorch/pytorch/pull/206494))
- [dynamo] Drop BuiltinVariable members that TypeVariable now provides ([#203685](https://github.com/pytorch/pytorch/pull/203685))
- [dynamo] Look up the code entry once in CompilePackage._add_function ([#206995](https://github.com/pytorch/pytorch/pull/206995))
- [dynamo] Drop _get_code_source's unneeded nonlocal seen ([#206996](https://github.com/pytorch/pytorch/pull/206996))
- [dynamo] Name SourceInfo.check_unchanged's loop variable inlined ([#206997](https://github.com/pytorch/pytorch/pull/206997))
- [dynamo] Write the stitched entry directly in DynamoStore.save_cache_entry ([#206998](https://github.com/pytorch/pytorch/pull/206998))
- [dynamo] Refresh DynamoStore's stale docstrings ([#206999](https://github.com/pytorch/pytorch/pull/206999))
- Adjust tests in preparation for C++ fake tensors ([#191798](https://github.com/pytorch/pytorch/pull/191798))
### security
