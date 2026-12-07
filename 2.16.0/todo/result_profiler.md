
# Release notes worksheet: profiler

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

## profiler
### bc breaking
- [Profiler] Remove deprecated adjust_profiler_step experimental config option ([#202132](https://github.com/pytorch/pytorch/pull/202132))
- [Profiler] Ensure export_chrome_trace reports file opening failures ([#203080](https://github.com/pytorch/pytorch/pull/203080))
- [Profiler] Decide Kineto GPU tracing per session, not per process ([#202625](https://github.com/pytorch/pytorch/pull/202625))
### deprecation
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
- [MemoryViz] Fix expandable segment timelines and creation stacks ([#199348](https://github.com/pytorch/pytorch/pull/199348))
- #200605  Add optional zstd compression for trace exports ([#200614](https://github.com/pytorch/pytorch/pull/200614))
- [profiler] Don't read poisoned storage data pointers when recording shapes ([#200964](https://github.com/pytorch/pytorch/pull/200964))
- [Profiler] Move Kineto into torch/csrc/profiler/kineto (#201220) ([#201220](https://github.com/pytorch/pytorch/pull/201220))
- [profiler] Keep the files Kineto writes next to a compressed trace export (#202449) ([#202449](https://github.com/pytorch/pytorch/pull/202449))
- Profiler with modules warn explicit ([#202437](https://github.com/pytorch/pytorch/pull/202437))
- [profiler] Add profile._toggle_stack_collection() to stop Python stack tracing mid-session (#204076) ([#204076](https://github.com/pytorch/pytorch/pull/204076))
- [Profiler] Build the evaluate_function record name with string concatenation ([#205175](https://github.com/pytorch/pytorch/pull/205175))
- [profiler][cuspy] Decode buffers using saved record layouts ([#205783](https://github.com/pytorch/pytorch/pull/205783))
- [Profiler] Use system_clock timestamp for no-Kineto windows/mac builds ([#206495](https://github.com/pytorch/pytorch/pull/206495))
- [profiler] Keep CPU events within the trace end (#206299) ([#206299](https://github.com/pytorch/pytorch/pull/206299))
### not user facing
- [Profiler] Lint fixes in Kineto to align with PyTorch's linter (Part 1) ([#199807](https://github.com/pytorch/pytorch/pull/199807))
- [profiler] Fix exit crashes when a profiler is left running ([#195837](https://github.com/pytorch/pytorch/pull/195837))
- [profiler] Track trace finalization wall time (#200571) ([#200571](https://github.com/pytorch/pytorch/pull/200571))
- [Profiler] Lint preparations for Kineto to move to the Profiler dir ([#200943](https://github.com/pytorch/pytorch/pull/200943))
- [Profiler] Preemptively exclude new Kineto paths from lint + don't include public headers in CMake ([#200966](https://github.com/pytorch/pytorch/pull/200966))
- [Profiler] Move dynolog to third_party library ([#202105](https://github.com/pytorch/pytorch/pull/202105))
- [Profiler] Pull out PM sampling controller unit tests into their own file ([#202107](https://github.com/pytorch/pytorch/pull/202107))
- [PROFILER] Suppress warning for collective communication activities. ([#202219](https://github.com/pytorch/pytorch/pull/202219))
- [XPU][PROFILER] Enable `XPU_SYNC` activity type. ([#200960](https://github.com/pytorch/pytorch/pull/200960))
- [profiler] Close open Python frames at tracer stop time (#203632) ([#203632](https://github.com/pytorch/pytorch/pull/203632))
- [profiler] Register the MTIA memory tracer only when an MTIA device is present (#204631) ([#204631](https://github.com/pytorch/pytorch/pull/204631))
- [profiler] Keep early HES subscriber-scoped without freezing configuration ([#205163](https://github.com/pytorch/pytorch/pull/205163))
- [profiler] Give the execution-trace pt2 tests a private inductor cache dir ([#204041](https://github.com/pytorch/pytorch/pull/204041))
- [Profiler] Make GlobalCallbackSession leaky ([#201655](https://github.com/pytorch/pytorch/pull/201655))
- [Profiler] Read the TF32 matmul setting once per profiling session ([#205209](https://github.com/pytorch/pytorch/pull/205209))
- [Profiler] Exclude XPU runtime/driver events from External id fallbac… ([#204196](https://github.com/pytorch/pytorch/pull/204196))
- [profiler][test] Drop the CUDA 13.5 HES skip in test_cuspy_kineto_parity ([#205861](https://github.com/pytorch/pytorch/pull/205861))
- [profiler][cuspy] Share decoder code with the benchmark ([#205959](https://github.com/pytorch/pytorch/pull/205959))
- [profiler][cuspy] Use native CUDA event graph node IDs ([#206322](https://github.com/pytorch/pytorch/pull/206322))
- [Profiler] Store concrete scalar-list inputs by value ([#205302](https://github.com/pytorch/pytorch/pull/205302))
- [profiler] Add an experimental _stop_collection() to end a trace before processing it (#205581) ([#205581](https://github.com/pytorch/pytorch/pull/205581))
- [profiler] Prevent Cuspy pftrace CSR offset overflow ([#206570](https://github.com/pytorch/pytorch/pull/206570))
- [XPU][Profiler][UT]Enable TestProfilerEventsParityDevice and TestProfilerDeviceStopped ([#204787](https://github.com/pytorch/pytorch/pull/204787))
### security
