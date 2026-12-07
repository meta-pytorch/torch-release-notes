
# Release notes worksheet: releng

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

## releng
### bc breaking
- Windows CUDA wheels now load the CUDA runtime libraries from NVIDIA's PyPI packages instead of bundling them ([#194056](https://github.com/pytorch/pytorch/pull/194056), [#202589](https://github.com/pytorch/pytorch/pull/202589))

  Windows CUDA wheels no longer ship the CUDA runtime DLLs in `torch/lib`. They declare `cuda-toolkit`, `cuda-pathfinder`, `nvidia-cudnn-cu13` and `nvidia-cusparselt-cu13` as dependencies, and `import torch` locates each CUDA library through `cuda-pathfinder`, as Linux CUDA wheels already do. This shrinks the Windows wheel to about 277 MB and avoids loading duplicate copies of the CUDA DLLs when several packages in one process ship their own. `pip install` installs the new dependencies automatically. Installs that skip dependencies (`pip install --no-deps`, offline copies of the `torch` wheel alone) must install them too. If a library cannot be found, `import torch` warns `cuda-pathfinder is unable to find <lib> lib in the current python environment or sys PATH variable`, and if `cuda-pathfinder` itself is missing it warns `cuda-pathfinder is not installed or is unable to find DLLs; falling back to CUDA DLLs from the torch package.`

  Version 2.15:
  ```bash
  # CUDA DLLs bundled in the torch wheel
  pip install torch --index-url https://download.pytorch.org/whl/cu132
  ```

  Version 2.16:
  ```bash
  # torch plus the NVIDIA CUDA runtime packages it now depends on
  pip install torch --index-url https://download.pytorch.org/whl/cu132
  ```
  <!-- REVIEW: Not run (needs Windows with a GPU). Confirm the BC framing and that download.pytorch.org serves the nvidia-*/cuda-toolkit Windows packages; #202589 only hardens this new loading path, so it is folded in here. -->
- Cuspy (`torch.profiler.CuspyConfig`) now requires a PyTorch build with CUDA 13.5 or newer and libcupti 13.5 or newer ([#203609](https://github.com/pytorch/pytorch/pull/203609))

  In 2.15, Cuspy accepted any build with libcupti 13.3 or newer. Because the `cupti-python` wheel can bring a libcupti newer than the toolkit, that check passed on CUDA 13.2 builds, where Cuspy could hang. Cuspy now also checks `torch.version.cuda`. On the default CUDA 13.2 wheels and on CUDA 13.4 wheels, starting a Cuspy profile raises `RuntimeError: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2`, and a libcupti older than 13.5 raises `RuntimeError: Cuspy requires libcupti >= 130500; ...`. `torch.cuda.graph` Python launch stacks (`annotation_config={"record_py_stacks": True}`) rely on Cuspy and have the same requirement. To keep using Cuspy, install the CUDA 13.5 wheels.

  Version 2.15:
  ```python
  >>> import torch
  >>> from torch.profiler import profile, ProfilerActivity, ProfilerActivityConfig, CuspyConfig
  >>> cuda_config = ProfilerActivityConfig(profiler_configs=[CuspyConfig()])
  >>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cuda_config}]) as prof:
  ...     torch.ones(1024, device="cuda").sum()
  # profiles on a CUDA 13.2 build with libcupti >= 13.3
  ```

  Version 2.16:
  ```python
  >>> with profile(activities=[ProfilerActivity.CPU, {ProfilerActivity.CUDA: cuda_config}]) as prof:
  ...     torch.ones(1024, device="cuda").sum()
  RuntimeError: Cuspy requires a PyTorch build with CUDA >= 13.5; this build reports CUDA 13.2
  ```
  ```bash
  # Use the CUDA 13.5 wheels instead
  pip install torch --index-url https://download.pytorch.org/whl/cu135
  ```
  <!-- REVIEW: Not run (needs a CUDA GPU); error text is from torch/profiler/_cuspy/core.py on the release branch. Confirm the error surfaces at profile start, and consider routing to profiler (the PR is labeled releng). -->
- ROCm 7.14 wheels are no longer published; ROCm wheels are built for ROCm 10.1 ([#196753](https://github.com/pytorch/pytorch/pull/196753))

  PyTorch 2.15 published `rocm7.14` and `rocm10.0` wheels. This change replaces ROCm 7.14 with ROCm 10.1 in the binary builds and in trunk CI. Users on ROCm 7.14 should upgrade their ROCm install or stay on PyTorch 2.15.

  Version 2.15:
  ```bash
  pip install torch --index-url https://download.pytorch.org/whl/rocm7.14
  ```

  Version 2.16:
  ```bash
  pip install torch --index-url https://download.pytorch.org/whl/rocm10.1
  ```
  <!-- REVIEW: The release branch builds ROCm 10.1 and 10.2 (10.0 is dropped by a PR in another slice); merge with the ROCm 10.2 / 10.0-drop entries when grouping. -->
### deprecation
### new features
- Publish ROCm preview nightly wheels that follow AMD's preview ROCm SDK, for Python 3.12 and newer, on the `https://download.pytorch.org/whl/nightly/rocm-preview` index; release builds do not include them ([#200409](https://github.com/pytorch/pytorch/pull/200409))
### improvements
- Add CUDA 13.5 (`cu135`) wheel and libtorch builds for Linux x86_64 and Linux aarch64, and build MAGMA for CUDA 13.5 on Windows ([#204391](https://github.com/pytorch/pytorch/pull/204391), [#204828](https://github.com/pytorch/pytorch/pull/204828))
- Upgrade cuDNN from 9.26 to 9.28.1 for the CUDA 13.2, 13.4 and 13.5 builds on Linux and Windows ([#204817](https://github.com/pytorch/pytorch/pull/204817))
- Add GB300 smoke tests on CUDA 13.4 to CI ([#200639](https://github.com/pytorch/pytorch/pull/200639))
- Build the Python 3.15 and 3.15t wheels with the final CPython 3.15 release instead of 3.15.0rc2 ([#203429](https://github.com/pytorch/pytorch/pull/203429))
- Re-enable Inductor's Origami GEMM heuristics on ROCm 10.0 and newer when `rocm-origami` 0.0.3 or newer is installed; older versions log a warning and disable Origami ([#201122](https://github.com/pytorch/pytorch/pull/201122))
- Raise the `torch` wheel's minimum `typing-extensions` requirement from 4.13.0 to 4.15.0 ([#186969](https://github.com/pytorch/pytorch/pull/186969))
- Install the pinned dependencies of `torch`, `torchvision` and `torchaudio` in their own layer of the official PyTorch Docker images, so pulling a newer image re-downloads only the layer that holds the PyTorch packages when the dependency pins have not changed; previously every nightly image replaced one 3.3 GB layer ([#203226](https://github.com/pytorch/pytorch/pull/203226))
  <!-- REVIEW: The PR measured the problem on nightly images only and left layer reuse to be checked after merge; confirm the reuse works and whether release images (not just nightlies) benefit. -->
- Add CUDA 13.5 (`cu135`) Windows wheels with cuDNN 9.27.0.42, build the CUDA 13.5 manylinux builder images for x86_64 and aarch64, the CUDA 13.5 MAGMA package and the official CUDA 13.5 Docker images, and test CUDA 13.5 in periodic CI ([#205032](https://github.com/pytorch/pytorch/pull/205032), [#204535](https://github.com/pytorch/pytorch/pull/204535), [#203610](https://github.com/pytorch/pytorch/pull/203610), [#203611](https://github.com/pytorch/pytorch/pull/203611), [#203612](https://github.com/pytorch/pytorch/pull/203612), [#205742](https://github.com/pytorch/pytorch/pull/205742), [#204724](https://github.com/pytorch/pytorch/pull/204724))
  <!-- REVIEW: merge with the CUDA 13.5 Linux wheel entry (#204391, another slice) so 2.16 has one CUDA 13.5 entry. -->
- Annotate the batched memcpy nodes that CUDA 13.5 can capture in CUDA graphs, so `torch.cuda.graph` kernel annotations cover them ([#205997](https://github.com/pytorch/pytorch/pull/205997))
  <!-- REVIEW: labeled `release notes: releng`, but this is a CUDA graph annotation change; consider moving it to the cuda worksheet. -->
- Compress the ahead-of-time compiled CuTeDSL and Triton kernels embedded in CUDA builds to shrink the CUDA wheels; the native-AOT build stage now requires `cuda-bindings>=13.2,<14` ([#205671](https://github.com/pytorch/pytorch/pull/205671))
  <!-- REVIEW: the PR gives per-kernel savings only; add the wheel size reduction if known. -->
- Build the XPU Triton wheel as a single `cp312-abi3` wheel for Python 3.12 and newer on Linux and Windows, instead of one wheel per Python version (free-threaded 3.14t and 3.15t keep their own wheels) ([#205857](https://github.com/pytorch/pytorch/pull/205857))
- Update the `intel-pti` dependency of the XPU wheels to 1.2.1 ([#206796](https://github.com/pytorch/pytorch/pull/206796))
- Enable per-collective configs on the `nccl` (nccl2) backend with RCCL 2.31+ on ROCm, and use native `ncclGather` there instead of the send/recv fallback ([#202250](https://github.com/pytorch/pytorch/pull/202250))
  <!-- REVIEW: label `release notes: releng`; the change is in c10d's nccl2 backend, so the owner may prefer distributed (c10d) or rocm -->
- Upgrade the XPU support packages to Intel oneAPI Deep Learning Essentials 2026.2 and OMIX 0.5.0 on Linux and Windows ([#202396](https://github.com/pytorch/pytorch/pull/202396))
- Upgrade NCCL to 2.32.3 for CUDA 13.0, 13.2 and 13.4 builds; CUDA 12.6 builds stay on NCCL 2.29.3 to keep sm50 support ([#199979](https://github.com/pytorch/pytorch/pull/199979))
  <!-- REVIEW: The skip-3 slice also lists this PR (the other land); keep only one entry. -->
- Upgrade NCCL to 2.32.3 in the CUDA 13.0, 13.2 and 13.4 wheels; CUDA 12.6 wheels stay on NCCL 2.29.3 for sm50 support ([#199979](https://github.com/pytorch/pytorch/pull/199979))
### bug fixes
- Fix `torch.xpu.device_count()` ignoring `ONEAPI_DEVICE_SELECTOR` before XPU initialization, which reported GPUs the selector hid and made `init_process_group()` pick an XCCL backend that then failed to initialize ([#202844](https://github.com/pytorch/pytorch/pull/202844))
- Fix `pip check` reporting `nvidia-cusparselt-cu13 0.8.1 is not supported on this platform` after installing the Linux aarch64 CUDA 13 wheels: the CUDA 13 wheels now require `nvidia-cusparselt-cu13==0.8.1.post1`, which has the same libraries and corrected wheel metadata ([#202090](https://github.com/pytorch/pytorch/pull/202090))
- Move the CUDA 13.4 wheels to CUDA 13.4.3 and pin cuBLAS 13.4.3.11 in the CUDA 13.2 Linux wheels, picking up cuBLAS fixes for incorrect results in out-of-place fixed-point emulation matmul, Ozaki double-complex BLAS3 routines, Ozaki-I FP64 emulation on B200/GB200, and cuBLASLt grouped GEMM on Blackwell ([#203545](https://github.com/pytorch/pytorch/pull/203545))
  <!-- REVIEW: the CUDA 13.4 Linux wheels keep their `nvidia-cublas>=13.7.0.27,<=13.8.1.7` pin; check that they actually get the fixed cuBLAS. -->
- Make MPS available on virtualized Apple GPUs, such as GitHub-hosted macOS runners, which were skipped with the warning `Skipping device ... that does not support Metal 2.0` ([#202928](https://github.com/pytorch/pytorch/pull/202928))
- Update the bundled MKL to 2026.2.0 in x86 Linux and Windows wheels. This fixes `torch.linalg.svd` raising `LinAlgError` on well-conditioned matrices with tightly clustered singular values. Float32 BLAS and LAPACK results on x86 can change slightly ([#203059](https://github.com/pytorch/pytorch/pull/203059))
### performance
- Build macOS wheels with oneDNN, using Accelerate as its BLAS, and stop using NNPACK on macOS. On Apple silicon, CPU convolutions are about 2.6x faster than in 2.15 (geometric mean), and LSTMs are 1.35-2x faster for batch sizes of 4 or more ([#203227](https://github.com/pytorch/pytorch/pull/203227), [#204481](https://github.com/pytorch/pytorch/pull/204481))
  <!-- REVIEW: #204481 also drops USE_PYTORCH_METAL_EXPORT (optimize_for_mobile(backend="metal")) and USE_COREML_DELEGATE from macOS wheels. Not listed as BC because torch.jit.script/trace/load are absent in the 2.16 RC, so no public path reaches them; confirm. -->
- Run the grouped mm operator microbenchmarks on B200 in CI ([#204487](https://github.com/pytorch/pytorch/pull/204487))
### docs
- Move the `torch.distributed` submodule pages (`distributed.tensor`, FSDP, RPC, elastic and others) under `distributed/` in the docs; the old URLs redirect, but drop their `#anchors` ([#200857](https://github.com/pytorch/pytorch/pull/200857))
- Remove the pre-review step from the pull request lifecycle in `CONTRIBUTING.md` and the maintainer guide: triaged PRs now go straight to review ([#204234](https://github.com/pytorch/pytorch/pull/204234))
### devs
- Require scikit-build-core 1.1.1 to build from source. Editable installs (`pip install -e .`) now keep their compiled artifacts in `build/install/<wheel tag>/` instead of zipping them into a wheel on every install, which saved several GB and about five minutes per debug rebuild. Set `SKBUILD_EDITABLE_REBUILD_DIR` to keep editable installs from separate build trees apart ([#200913](https://github.com/pytorch/pytorch/pull/200913))
- Apply one precedence rule to every build option forwarded from the environment: environment variables win over `-D`/`cmake.define`, which win over `pyproject.toml`, which wins over the build directory's cache. `BLAS`, `MKL_THREADING`, `TORCH_CUDA_ARCH_LIST` and `CUDNN_*` set in the shell now re-apply on every build, as `USE_*` and `BUILD_*` already did ([#201666](https://github.com/pytorch/pytorch/pull/201666))
- Build oneDNN by default (`USE_MKLDNN=ON`) on all AArch64 CPUs, including Apple silicon Macs; Windows arm64 builds set `USE_MKLDNN=0` explicitly to keep their current behavior ([#203582](https://github.com/pytorch/pytorch/pull/203582))
- Remove the `TH_BINARY_BUILD` environment variable from the wheel builds; the MAGMA-related link settings it controlled now follow the build configuration (MKL with CUDA on Linux, MAGMA on Windows) ([#204482](https://github.com/pytorch/pytorch/pull/204482))
- Let downstream Linux wheel builds customize runtime dependency bundling, runtime library paths and platform tags in `repair_wheel.py` with `PYTORCH_RUNTIME_DEPENDENCY_POLICY=custom`, `PYTORCH_CUSTOM_WHEEL_DEPENDENCY_HOOK` and `PYTORCH_CUSTOM_WHEEL_PLATFORM_TAG` ([#201033](https://github.com/pytorch/pytorch/pull/201033))
- Support GitHub-native PR stacks in the PyTorch merge bot: `@pytorchbot merge` lands every open PR from the bottom of the stack up to the commented one, one commit per PR; `@pytorchbot revert` also reverts the stacked PRs that landed on top; and `@pytorchbot rebase` merges the target branch into the stack's branches instead of force-pushing ([#199713](https://github.com/pytorch/pytorch/pull/199713), [#199714](https://github.com/pytorch/pytorch/pull/199714), [#199715](https://github.com/pytorch/pytorch/pull/199715), [#199716](https://github.com/pytorch/pytorch/pull/199716), [#199717](https://github.com/pytorch/pytorch/pull/199717))
- Ask contributors to keep PR stacks under 10 PRs (new "Keep PR stacks small" section in `CONTRIBUTING.md`); the automated PR review requests changes on the 10th and later PRs of a ghstack stack ([#202800](https://github.com/pytorch/pytorch/pull/202800))
- Make the Linux wheel build script respect explicitly set `USE_MKLDNN`, `USE_MKLDNN_ACL`, `ACL_ROOT_DIR` and `BLAS` on aarch64 instead of overwriting them, so downstream builds can use other BLAS and oneDNN configurations ([#201021](https://github.com/pytorch/pytorch/pull/201021))
- Make CUDA wheels built with an unset or empty `PYTORCH_EXTRA_INSTALL_REQUIREMENTS` still declare their Triton dependency ([#201025](https://github.com/pytorch/pytorch/pull/201025))
- Move the Kineto sources from the `third_party/kineto` submodule into `torch/csrc/profiler/kineto` ([#201220](https://github.com/pytorch/pytorch/pull/201220))
### not user facing
- Bump pip from 26.1.2 to 26.2 in the CI Docker images ([#195637](https://github.com/pytorch/pytorch/pull/195637))
- Bump aiohttp from 3.14.3 to 3.14.4 in the CI Docker images ([#201463](https://github.com/pytorch/pytorch/pull/201463))
- Bump transformers from 5.13.0 to 5.14.1 in the CI commit pins ([#190194](https://github.com/pytorch/pytorch/pull/190194))
- Bump setuptools from 78.1.1 to 84.1.0 in the CI Docker images ([#201914](https://github.com/pytorch/pytorch/pull/201914))
- Bump pillow from 12.3.0 to 13.0.0 in the CI Docker images ([#201578](https://github.com/pytorch/pytorch/pull/201578))
- Remove the per-test Metal debug and shader-validation runs from macOS MPS CI ([#200630](https://github.com/pytorch/pytorch/pull/200630))
- Update the ROCm preview CI wheel to 10.2.0a20261014 and run the preview jobs on Python 3.11 ([#199316](https://github.com/pytorch/pytorch/pull/199316))
- Remove the readiness rubric and write hook from the hardened PR review ([#201133](https://github.com/pytorch/pytorch/pull/201133))
- Finish moving Kineto into PyTorch: relocate its documentation, update path references and remove obsolete CI patterns ([#201671](https://github.com/pytorch/pytorch/pull/201671))
- Move the remaining CI, Docker and helper jobs from Python 3.10 to 3.11 ([#202069](https://github.com/pytorch/pytorch/pull/202069))
- Pin third-party CI dependencies and GitHub Actions by full commit SHA ([#202109](https://github.com/pytorch/pytorch/pull/202109))
- Stop building and installing torchcomms in CI ([#202425](https://github.com/pytorch/pytorch/pull/202425))
- Install nccl4py in the CI images instead of at test time ([#202401](https://github.com/pytorch/pytorch/pull/202401))
- Run the cpp_wrapper pass of `test_cpu_repro` periodically on a CPU runner ([#203052](https://github.com/pytorch/pytorch/pull/203052))
- Configure link-or-close actions for umbrella issues in the issue triage bot ([#202962](https://github.com/pytorch/pytorch/pull/202962))
- Use Python 3.11 across lint tooling and drop the ruff py310 target pin ([#203051](https://github.com/pytorch/pytorch/pull/203051))
- Run a CI test shard against an editable install ([#203390](https://github.com/pytorch/pytorch/pull/203390))
- Bump the scikit-build-core CI pin to 1.1.2 ([#204247](https://github.com/pytorch/pytorch/pull/204247))
- Install pyzes in the XPU CI images ([#204663](https://github.com/pytorch/pytorch/pull/204663))
- Split the OSS CI merge rule into per-area Dev Infra rules ([#204963](https://github.com/pytorch/pytorch/pull/204963))
- Add malfet and zklaus as shared owners of docker, build and CD ([#204964](https://github.com/pytorch/pytorch/pull/204964))
- Add zxiiro as a shared owner of CI runners ([#204965](https://github.com/pytorch/pytorch/pull/204965))
- Run the Cuspy/CUPTI tests on B200 for PRs that touch Cuspy ([#203844](https://github.com/pytorch/pytorch/pull/203844))
- Add host function signatures and the eager launch for CuTeDSL user kernels ([#203537](https://github.com/pytorch/pytorch/pull/203537))
- Add functionalization and the written-argument overlap check for CuTeDSL user-kernel higher-order operators ([#202443](https://github.com/pytorch/pytorch/pull/202443))
  <!-- REVIEW: #202443 and #203537 are internal steps of the CuTeDSL user-kernel stack (labeled releng); the user-facing entry belongs with the wrap_cutedsl / torch.compile PRs in the inductor or dynamo worksheets. -->
- Enable full FakeTensor and compiler CI coverage for the native C++ FakeTensor mode ([#205094](https://github.com/pytorch/pytorch/pull/205094))
- Add @fffrog as reviewer for PRs to testcase refactoring ([#199835](https://github.com/pytorch/pytorch/pull/199835))
- Switch the CI image jenkins user from uid 1000 to 1001 ([#199360](https://github.com/pytorch/pytorch/pull/199360))
- Set `NVSHMEM_MAX_TEAMS` for distributed tests ([#199727](https://github.com/pytorch/pytorch/pull/199727))
- Update the pinned vision hash ([#199870](https://github.com/pytorch/pytorch/pull/199870), [#200210](https://github.com/pytorch/pytorch/pull/200210), [#200344](https://github.com/pytorch/pytorch/pull/200344))
- Update the pinned audio hash ([#199869](https://github.com/pytorch/pytorch/pull/199869), [#200208](https://github.com/pytorch/pytorch/pull/200208))
- Update the pinned torchtitan hash ([#199868](https://github.com/pytorch/pytorch/pull/199868), [#200209](https://github.com/pytorch/pytorch/pull/200209), [#200342](https://github.com/pytorch/pytorch/pull/200342), [#200573](https://github.com/pytorch/pytorch/pull/200573), [#200702](https://github.com/pytorch/pytorch/pull/200702))
- Update the pinned triton hash ([#199989](https://github.com/pytorch/pytorch/pull/199989))
- Stop double-running Inductor tests in CUDA trunk CI ([#199291](https://github.com/pytorch/pytorch/pull/199291))
- Lower the pr-sanity-check LOC limit from 2000 to 1500 ([#199934](https://github.com/pytorch/pytorch/pull/199934))
- Relax the PR base restriction for ghstack PRs in auto PR triage ([#199927](https://github.com/pytorch/pytorch/pull/199927))
- Limit ROCm CI builds to the GPU architectures each workflow tests ([#197004](https://github.com/pytorch/pytorch/pull/197004))
- Post the automated PR review as a native GitHub review ([#199734](https://github.com/pytorch/pytorch/pull/199734))
- Update the Metamates merge rule ([#199990](https://github.com/pytorch/pytorch/pull/199990), [#200343](https://github.com/pytorch/pytorch/pull/200343))
- Restore the h100-fabric test job on CUDA 13.2 ([#200060](https://github.com/pytorch/pytorch/pull/200060))
- Clarify the testcase_refactoring ownership description in auto PR triage ([#200162](https://github.com/pytorch/pytorch/pull/200162))
- Re-review contributor pushes in the hardened PR review ([#200156](https://github.com/pytorch/pytorch/pull/200156))
- Suggest trying a nightly build in the bug report templates ([#200205](https://github.com/pytorch/pytorch/pull/200205))
- Define "ready for review" and move the label decision out of the automated review ([#199956](https://github.com/pytorch/pytorch/pull/199956))
- Add an AArch64 Clang build Docker image ([#198634](https://github.com/pytorch/pytorch/pull/198634))
- Create an empty workflow to populate ClickHouse owners ([#200327](https://github.com/pytorch/pytorch/pull/200327))
- Model CUDA architecture families explicitly in the native AOT build tooling ([#198229](https://github.com/pytorch/pytorch/pull/198229))
- Add green-context tests to the B200 smoke coverage ([#199593](https://github.com/pytorch/pytorch/pull/199593))
- Run MI300 distributed CI jobs on the 2-GPU runner label ([#199519](https://github.com/pytorch/pytorch/pull/199519))
- Clean up orphaned containers on XPU CI runners and stop killing co-tenant runners ([#200719](https://github.com/pytorch/pytorch/pull/200719))
- Remove unused EC2 runner labels and the arc.yaml runner mapping ([#200315](https://github.com/pytorch/pytorch/pull/200315))
- Get the job id from `job.check_run_id` in get-workflow-job-id ([#200226](https://github.com/pytorch/pytorch/pull/200226))
- Add ROCm preview Docker builders ([#193185](https://github.com/pytorch/pytorch/pull/193185))
- Add @riccardofelluga to the dynamo merge rules ([#200783](https://github.com/pytorch/pytorch/pull/200783))
- Forward `lf_runners` from the determinator into `_linux-build.yml` callers ([#198550](https://github.com/pytorch/pytorch/pull/198550))
- Bump the FlashAttention 3 pin and upload its wheels for CUDA 13.2 and 13.4 ([#200801](https://github.com/pytorch/pytorch/pull/200801))
- Restrict the LF runner fleet to the allowlisted runner types ([#200862](https://github.com/pytorch/pytorch/pull/200862))
- Promote google-pytorch/torch_tpu from L1 to L2 in the CI allowlist ([#200004](https://github.com/pytorch/pytorch/pull/200004))
- Add the TEST_LINTER linter for test case checks ([#190173](https://github.com/pytorch/pytorch/pull/190173))
- Narrow testcase_refactoring ownership and rename it accelerator_test_refactoring in auto PR triage ([#200317](https://github.com/pytorch/pytorch/pull/200317))
- Add a FlyDSL API for rocSHMEM device operations in the private `torch.distributed._symmetric_memory._rocshmem_flydsl` module ([#200346](https://github.com/pytorch/pytorch/pull/200346))
- Allow read-only `gh issue view` and `gh pr view` in @claude CI jobs ([#200721](https://github.com/pytorch/pytorch/pull/200721))
- Remove stale docathon label sync workflow ([#200975](https://github.com/pytorch/pytorch/pull/200975))
- Pin Linux manywheel binary builds and tests to one CI runner fleet ([#200883](https://github.com/pytorch/pytorch/pull/200883))
- Update the pinned vision hash ([#200998](https://github.com/pytorch/pytorch/pull/200998))
- Update the pinned torchtitan hash ([#200997](https://github.com/pytorch/pytorch/pull/200997))
- Pin `setuptools` for the Windows FlashAttention 3 wheel build ([#200945](https://github.com/pytorch/pytorch/pull/200945))
- Mirror ciflow/docker PR images to GHCR for non-AWS runners ([#200989](https://github.com/pytorch/pytorch/pull/200989))
- Update a merge rule's approver list ([#201129](https://github.com/pytorch/pytorch/pull/201129))
- Update onnxruntime version to 1.28.0 ([#189331](https://github.com/pytorch/pytorch/pull/189331))
- Put GraphQL error details in the collapsed section of merge bot comments ([#201104](https://github.com/pytorch/pytorch/pull/201104))
- Run XPU CI on changes to Kineto's XPU plugin ([#198154](https://github.com/pytorch/pytorch/pull/198154))
- Ask authors to delete the pre-submission checklist in the PR template ([#200983](https://github.com/pytorch/pytorch/pull/200983))
- Let the MPS merge rule cover all tests ([#201140](https://github.com/pytorch/pytorch/pull/201140))
- Split the hardened automated PR review into a review stage and a schema-enforced findings stage ([#201131](https://github.com/pytorch/pytorch/pull/201131))
- Update the pinned torchtitan hash ([#201130](https://github.com/pytorch/pytorch/pull/201130))
- Update the pinned torchtitan hash ([#201318](https://github.com/pytorch/pytorch/pull/201318))
- Make the merge bot stop pushing after a successful push and fail when every push attempt fails ([#199712](https://github.com/pytorch/pytorch/pull/199712))
- Add deprecate-feature agent skill and AGENTS.md pointer ([#201299](https://github.com/pytorch/pytorch/pull/201299))
- Update the pinned torchtitan hash ([#201367](https://github.com/pytorch/pytorch/pull/201367))
- Update the pinned xla hash ([#201419](https://github.com/pytorch/pytorch/pull/201419))
- Consolidate AArch64 CUDA manywheel images ([#191486](https://github.com/pytorch/pytorch/pull/191486))
- Move macOS M2 jobs off macos-m2-15 ([#201231](https://github.com/pytorch/pytorch/pull/201231))
- Update the pinned torchtitan hash ([#201492](https://github.com/pytorch/pytorch/pull/201492))
- Re-enable macOS M2 trunk mps and perf nightly, add macos-m2-27 MPS coverage ([#201517](https://github.com/pytorch/pytorch/pull/201517))
- Raise the automated PR review's finding message cap and tell its second stage about it ([#201566](https://github.com/pytorch/pytorch/pull/201566))
- Update the pinned torchtitan hash ([#201587](https://github.com/pytorch/pytorch/pull/201587))
- Move the CUDA 13.2 arm64 CI jobs from unstable to trunk ([#201588](https://github.com/pytorch/pytorch/pull/201588))
- Update a merge rule's approver list ([#201687](https://github.com/pytorch/pytorch/pull/201687))
- Introduce macOS 27 for binary builds and MPS tests ([#196384](https://github.com/pytorch/pytorch/pull/196384))
- Update the pinned torchtitan hash ([#201785](https://github.com/pytorch/pytorch/pull/201785))
- Update the pinned vision hash ([#201786](https://github.com/pytorch/pytorch/pull/201786))
- Update the pinned triton hash ([#201586](https://github.com/pytorch/pytorch/pull/201586))
- Demote pytorch/crcr-test from L3 to L2 in the cross-repo CI relay ([#201595](https://github.com/pytorch/pytorch/pull/201595))
- Add c10 utilities merge rule with r-barnes as approver ([#201877](https://github.com/pytorch/pytorch/pull/201877))
- Write code owners to the CI database ([#201911](https://github.com/pytorch/pytorch/pull/201911))
- Update the pinned vision hash ([#201919](https://github.com/pytorch/pytorch/pull/201919))
- Update the pinned torchtitan hash ([#201918](https://github.com/pytorch/pytorch/pull/201918))
- Pin nvidia-cutlass-dsl 4.8.1, including for FlashAttention 4 ([#201926](https://github.com/pytorch/pytorch/pull/201926))
- Update the pinned torchtitan hash ([#201969](https://github.com/pytorch/pytorch/pull/201969))
- Update the pinned xla hash ([#202033](https://github.com/pytorch/pytorch/pull/202033))
- Fix the merge bot not recognizing Dependabot ([#202089](https://github.com/pytorch/pytorch/pull/202089))
- Bump uv and pip in vLLM CI for the eMudhra CA fix ([#202102](https://github.com/pytorch/pytorch/pull/202102))
- Promote pytorch/crcr-test from L2 to L4 in the cross-repo CI relay ([#202016](https://github.com/pytorch/pytorch/pull/202016))
- Show the automated review its earlier findings and people's reactions ([#201907](https://github.com/pytorch/pytorch/pull/201907))
- Update the pinned torchtitan hash ([#202160](https://github.com/pytorch/pytorch/pull/202160))
- Update the pinned triton hash ([#202159](https://github.com/pytorch/pytorch/pull/202159))
- Require certifi>=2026.10.23 ([#202106](https://github.com/pytorch/pytorch/pull/202106))
- Bump uv from 0.11.15 to 0.13.4 in /.ci/lumen_cli ([#201577](https://github.com/pytorch/pytorch/pull/201577))
- Add amjames to Dynamo merge rules ([#202226](https://github.com/pytorch/pytorch/pull/202226))
- Remove dead XLA and macOS libtorch test paths from CI scripts ([#202086](https://github.com/pytorch/pytorch/pull/202086))
- Remove the remaining XLA CI plumbing ([#202262](https://github.com/pytorch/pytorch/pull/202262))
- Update a merge rule's approver list ([#202318](https://github.com/pytorch/pytorch/pull/202318))
- Drop NVTX rust bindings from the sdist ([#202220](https://github.com/pytorch/pytorch/pull/202220))
- Tag replies to merge and revert commands with their status ([#202142](https://github.com/pytorch/pytorch/pull/202142))
- Update the pinned audio hash ([#202317](https://github.com/pytorch/pytorch/pull/202317))
- Update the pinned torchtitan hash ([#202319](https://github.com/pytorch/pytorch/pull/202319))
- Bump gitpython from 3.1.62 to 3.2.1 in /.ci/lumen_cli ([#201784](https://github.com/pytorch/pytorch/pull/201784))
- Pin pytest==9.1.1 in inductor-benchmarks images ([#202385](https://github.com/pytorch/pytorch/pull/202385))
- Update the pinned vision hash ([#202320](https://github.com/pytorch/pytorch/pull/202320))
- Update a merge rule's approver list ([#202467](https://github.com/pytorch/pytorch/pull/202467))
- Mark the previous automated review in progress while a new one runs ([#202135](https://github.com/pytorch/pytorch/pull/202135))
- Add an agent composite action for issue triage on Bedrock ([#199566](https://github.com/pytorch/pytorch/pull/199566))
- Replace the Claude Code issue triage workflow with the pi harness ([#199555](https://github.com/pytorch/pytorch/pull/199555))
- Add jithunnair-amd to the ROCm merge rule and expand its file coverage ([#202146](https://github.com/pytorch/pytorch/pull/202146))
- Disable BuildKit provenance for CI images ([#202609](https://github.com/pytorch/pytorch/pull/202609))
- Install fsspec in the CI images ([#202400](https://github.com/pytorch/pytorch/pull/202400))
- Update the pinned torchtitan hash ([#202466](https://github.com/pytorch/pytorch/pull/202466))
- Add jgong5 to ROCm merge rule approvers ([#202674](https://github.com/pytorch/pytorch/pull/202674))
- Fetch zlib from GitHub releases in the `ubuntu-cross-riscv` CI image ([#189382](https://github.com/pytorch/pytorch/pull/189382))
- Add c_shim_mps.h to MPS merge rules ([#202756](https://github.com/pytorch/pytorch/pull/202756))
- Add torch-neuronx to the L2 allowlist of the cross-repo CI relay ([#202671](https://github.com/pytorch/pytorch/pull/202671))
- Validate Python metadata in the wheel smoke test ([#202787](https://github.com/pytorch/pytorch/pull/202787))
- Make test/conftest.py LogXMLReruns compatible with pytest 9.2 ([#202390](https://github.com/pytorch/pytorch/pull/202390))
- Bump filelock from 3.20.3 to 4.2.1 in /.ci/docker ([#202488](https://github.com/pytorch/pytorch/pull/202488))
- Don't rebuild a docker image whose tag already exists ([#202402](https://github.com/pytorch/pytorch/pull/202402))
- Update a merge rule's approver list ([#202855](https://github.com/pytorch/pytorch/pull/202855))
- Update the pinned torchtitan hash ([#202854](https://github.com/pytorch/pytorch/pull/202854))
- Layer the BC and libtorch_agnostic venvs over the CI image ([#202403](https://github.com/pytorch/pytorch/pull/202403))
- Make the automated PR review flag test-time package installs in Linux CI ([#202404](https://github.com/pytorch/pytorch/pull/202404))
- Weekly batched Dependabot version updates for the CI image requirements ([#202627](https://github.com/pytorch/pytorch/pull/202627))
- Update the pinned vision hash ([#202916](https://github.com/pytorch/pytorch/pull/202916))
- Update the pinned torchtitan hash ([#202915](https://github.com/pytorch/pytorch/pull/202915))
- Upload pre-BOLT libraries from aarch64 CUDA nightly builds ([#202470](https://github.com/pytorch/pytorch/pull/202470))
- Update the pinned torchtitan hash ([#202973](https://github.com/pytorch/pytorch/pull/202973))
- Add ivy-zhou and aelavender as DCP approvers and cover DCP tests in the DCP merge rule ([#202980](https://github.com/pytorch/pytorch/pull/202980))
- Add new files into testing section in merge_rules.yaml ([#203004](https://github.com/pytorch/pytorch/pull/203004))
- Always fan out reviewers and fact-check in the automated PR review ([#202952](https://github.com/pytorch/pytorch/pull/202952))
- Stop running three inductor-periodic CPU benchmark jobs twice ([#203076](https://github.com/pytorch/pytorch/pull/203076))
- Use a newer default model for automated issue triage ([#203124](https://github.com/pytorch/pytorch/pull/203124))
- Suggest possible duplicate issues without automatically closing them ([#202981](https://github.com/pytorch/pytorch/pull/202981))
- Make the automated PR review request changes when it finds a defect that must be fixed ([#202455](https://github.com/pytorch/pytorch/pull/202455))
- Check the hardened automated PR review's trusted skill surface against one list ([#202453](https://github.com/pytorch/pytorch/pull/202453))
- Count only a label's own repeats in the merge bot's `add_numbered_label` ([#202802](https://github.com/pytorch/pytorch/pull/202802))
- Pause between Dr.CI retries in the merge bot and log the error body ([#202124](https://github.com/pytorch/pytorch/pull/202124))
- Raise the automated review's changed-file cap from 100 to 300 ([#203217](https://github.com/pytorch/pytorch/pull/203217))
- Remove remaining CUDA 12.6 and 13.0 from nightly binary builds ([#203260](https://github.com/pytorch/pytorch/pull/203260))
- Reset the merge bot's local main before each merge attempt so a stacked PR lands only once ([#203139](https://github.com/pytorch/pytorch/pull/203139))
- Upload the hardened automated PR review's inputs to S3 ([#202623](https://github.com/pytorch/pytorch/pull/202623))
- Demote pytorch/crcr-test from L4 to L3 in the cross-repo CI relay ([#202179](https://github.com/pytorch/pytorch/pull/202179))
- Show the automated PR review the labels on the pull request ([#203298](https://github.com/pytorch/pytorch/pull/203298))
- Do not build legacy Metal backend in macOS CI ([#203327](https://github.com/pytorch/pytorch/pull/203327))
- Run `inductor_avx2` CI on real AVX2 hardware, and only its AVX2 tests ([#202988](https://github.com/pytorch/pytorch/pull/202988))
- Auto-label PRs that change binary dependency pins with ciflow/binaries ([#203379](https://github.com/pytorch/pytorch/pull/203379))
- Anchor automated PR review findings on a deleted file's removed lines ([#202456](https://github.com/pytorch/pytorch/pull/202456))
- Make automated PR re-reviews settle earlier findings instead of raising new objections ([#202634](https://github.com/pytorch/pytorch/pull/202634))
- Give automated PR re-reviews the interdiff since the last automated review ([#202667](https://github.com/pytorch/pytorch/pull/202667))
- Update Metamates merge rule ([#203299](https://github.com/pytorch/pytorch/pull/203299))
- [vision hash update] update the pinned vision hash ([#203135](https://github.com/pytorch/pytorch/pull/203135))
- [pr-review] Tell the author when a PR is too large for automated review ([#203136](https://github.com/pytorch/pytorch/pull/203136))
- [torchtitan hash update] update the pinned torchtitan hash ([#203134](https://github.com/pytorch/pytorch/pull/203134))
- [ROCm][CI] Run transformer tests on RX7900 ([#203391](https://github.com/pytorch/pytorch/pull/203391))
- [mergebot] Accept the path-named docker-builds workflow in the docker gate ([#203489](https://github.com/pytorch/pytorch/pull/203489))
- Add dsashidh and ayushsatyam146 to Dynamo merge rules ([#203419](https://github.com/pytorch/pytorch/pull/203419))
- Remove the duplicate compile-time autotune CI run ([#203624](https://github.com/pytorch/pytorch/pull/203624))
- [mergebot] Wait for every check of the PRs a stacked merge lands below the merged one ([#203691](https://github.com/pytorch/pytorch/pull/203691))
- Update Metamates merge rule ([#203708](https://github.com/pytorch/pytorch/pull/203708))
- [pr-review] Let meta-codesync start hardened re-reviews of co-dev PRs ([#203647](https://github.com/pytorch/pytorch/pull/203647))
- Move TestNestedTensorOpInfo to the periodic CI config ([#203064](https://github.com/pytorch/pytorch/pull/203064))
- Update timm to released v1.0.31 without import-time JIT interface ([#203783](https://github.com/pytorch/pytorch/pull/203783))
- [CI] Drop py3.11 dynamo_wrapped from pull, trunk already runs it ([#203768](https://github.com/pytorch/pytorch/pull/203768))
- [CI] Move py3.14 dynamo_wrapped from pull to trunk ([#203769](https://github.com/pytorch/pytorch/pull/203769))
- [pr-review] Withdraw automated change requests when `no automated review` is added ([#203477](https://github.com/pytorch/pytorch/pull/203477))
- Move the LLM TD heuristic to the test-infra embedding code ([#203467](https://github.com/pytorch/pytorch/pull/203467))
- [torchtitan hash update] update the pinned torchtitan hash ([#203707](https://github.com/pytorch/pytorch/pull/203707))
- Update Metamates merge rule ([#203880](https://github.com/pytorch/pytorch/pull/203880))
- [CI] Replace dynamo_wrapped in pull with 3.13 ([#203884](https://github.com/pytorch/pytorch/pull/203884))
- [torchtitan hash update] update the pinned torchtitan hash ([#203944](https://github.com/pytorch/pytorch/pull/203944))
- [CI] Fix the vLLM wheel build after vLLM moved use_existing_torch.py to tools/ ([#203960](https://github.com/pytorch/pytorch/pull/203960))
- [CI] Run Lint's collect_env jobs on ubuntu-24.04 ([#203982](https://github.com/pytorch/pytorch/pull/203982))
- Update Metamates merge rule ([#203997](https://github.com/pytorch/pytorch/pull/203997))
- [trymerge] Wait, bounded, for a failed job's classification that is still on the way ([#203462](https://github.com/pytorch/pytorch/pull/203462))
- [torchtitan hash update] update the pinned torchtitan hash ([#203996](https://github.com/pytorch/pytorch/pull/203996))
- [CI] Move crossref tests from pull to periodic ([#203396](https://github.com/pytorch/pytorch/pull/203396))
- Keep base branches of open PRs in delete_old_branches.py ([#204268](https://github.com/pytorch/pytorch/pull/204268))
- [CI] Record wheel sizes of Linux CI builds ([#204162](https://github.com/pytorch/pytorch/pull/204162))
- [BE-week] Skip GENERIC test classes on CUDA and ROCm jobs ([#203696](https://github.com/pytorch/pytorch/pull/203696))
- Update Metamates merge rule ([#204331](https://github.com/pytorch/pytorch/pull/204331))
- [ROCm] Update rocm preview wheel to 10.3.0a20261110 ([#202821](https://github.com/pytorch/pytorch/pull/202821))
- [CI] Update XPU not applicable test files in XPU_BLOCKLIST  ([#196950](https://github.com/pytorch/pytorch/pull/196950))
- [CI] Bump requests pin in filter-test-configs and upload-utilization-stats to 2.32.5 ([#204473](https://github.com/pytorch/pytorch/pull/204473))
- Update Metamates merge rule ([#204526](https://github.com/pytorch/pytorch/pull/204526))
- [torchtitan hash update] update the pinned torchtitan hash ([#204332](https://github.com/pytorch/pytorch/pull/204332))
- Add RBLN-SW/torch-rbln to CRCR allowlist as L1 ([#193925](https://github.com/pytorch/pytorch/pull/193925))
- [CD] Use ECR for ciflow/binaries when the PR has a ciflow/docker run ([#204497](https://github.com/pytorch/pytorch/pull/204497))
- Check mergeability of GitHub-native stacks ([#204314](https://github.com/pytorch/pytorch/pull/204314))
- apply-lint: tell authors when the lint commit breaks a GitHub stack ([#204306](https://github.com/pytorch/pytorch/pull/204306))
- [ROCm][CI] Run rocm-rx7900 tests as job pods without Docker-in-Docker ([#202786](https://github.com/pytorch/pytorch/pull/202786))
- [pr-review] A maintainer's thumbs-down settles an earlier finding ([#204550](https://github.com/pytorch/pytorch/pull/204550))
- [CI] Advisor: use a dedicated GitHub App token instead of GITHUB_TOKEN ([#204662](https://github.com/pytorch/pytorch/pull/204662))
- Update Metamates merge rule ([#204872](https://github.com/pytorch/pytorch/pull/204872))
- [torchtitan hash update] update the pinned torchtitan hash ([#204674](https://github.com/pytorch/pytorch/pull/204674))
- [torchtitan hash update] update the pinned torchtitan hash ([#204949](https://github.com/pytorch/pytorch/pull/204949))
- [torchtitan hash update] update the pinned torchtitan hash ([#205072](https://github.com/pytorch/pytorch/pull/205072))
- [torchci] Write and upload XPU test run reports ([#204848](https://github.com/pytorch/pytorch/pull/204848))
- [CD] Extract runtime path and dependency copying helpers for Linux wheels ([#201028](https://github.com/pytorch/pytorch/pull/201028))
- [CI] Remove the unused get_workflow_conclusion job from upload-test-stats ([#204840](https://github.com/pytorch/pytorch/pull/204840))
- [CI] Take the job id from job.check_run_id instead of the GitHub API ([#204839](https://github.com/pytorch/pytorch/pull/204839))
- [CI] Pin helion to 1.5.2 in docker images ([#205187](https://github.com/pytorch/pytorch/pull/205187))
- Add ROCm/pytorch-windows-ci to CRCR allowlist as L1. ([#204846](https://github.com/pytorch/pytorch/pull/204846))
- [CD] Remove redundant libgomp NEEDED replacement ([#201032](https://github.com/pytorch/pytorch/pull/201032))
- Hardened PR review: read with a dedicated App token in prepare ([#205406](https://github.com/pytorch/pytorch/pull/205406))
- Update Metamates merge rule ([#205417](https://github.com/pytorch/pytorch/pull/205417))
- [CI][XPU] Reduce noble-xpu CI image size by ~28GB ([#205281](https://github.com/pytorch/pytorch/pull/205281))
- [trymerge] Revive test_merge_ghstack_into, delete dead test_gql_retrieve_checksuites ([#203140](https://github.com/pytorch/pytorch/pull/203140))
- [CI] Support daily periodic tests with @periodic(hours=24) ([#203471](https://github.com/pytorch/pytorch/pull/203471))
- [CI] Add timeouts to the macOS build job ([#205598](https://github.com/pytorch/pytorch/pull/205598))
- Update Metamates merge rule ([#205599](https://github.com/pytorch/pytorch/pull/205599))
- [CI] Run the FA3 wheel upload in a dedicated environment with approval and an artifact preview ([#205576](https://github.com/pytorch/pytorch/pull/205576))
- [ROCm][CI] Hard-code MI350 runner labels (mi350.N and mi350.dpx.N) ([#203654](https://github.com/pytorch/pytorch/pull/203654))
- Add label_parents to OWNERSHIP.yaml and generate label_to_label.yml rules from it ([#205734](https://github.com/pytorch/pytorch/pull/205734))
- [ROCm] Remove DMA copy size workaround ([#205736](https://github.com/pytorch/pytorch/pull/205736))
- [trymerge] Test that lower stacked PRs skip the same checks as the top PR ([#205625](https://github.com/pytorch/pytorch/pull/205625))
- Update Metamates merge rule ([#205778](https://github.com/pytorch/pytorch/pull/205778))
- [pr-review] Run both review stages with claude-code-action's base-action ([#205735](https://github.com/pytorch/pytorch/pull/205735))
- [torchtitan hash update] update the pinned torchtitan hash ([#205416](https://github.com/pytorch/pytorch/pull/205416))
- [audio hash update] update the pinned audio hash ([#205777](https://github.com/pytorch/pytorch/pull/205777))
- [CRCR] Add versi379/pytorch-tccl-ci to the L2 allowlist (TCCL CI for MPS) ([#205400](https://github.com/pytorch/pytorch/pull/205400))
- [Auto PR Triage] Run on every PR, not only `open source` ones ([#205753](https://github.com/pytorch/pytorch/pull/205753))
- [ROCm][CI] Test manywheel binaries in the ECR builder image ([#199932](https://github.com/pytorch/pytorch/pull/199932))
- [mergebot] Run helper scripts from a copy staged at checkout ([#205960](https://github.com/pytorch/pytorch/pull/205960))
- [CI] Allow Click 8.4.2+ in TorchTitan tests ([#205878](https://github.com/pytorch/pytorch/pull/205878))
- [torchtitan hash update] update the pinned torchtitan hash ([#205963](https://github.com/pytorch/pytorch/pull/205963))
- [torchtitan hash update] update the pinned torchtitan hash ([#206041](https://github.com/pytorch/pytorch/pull/206041))
- [vision hash update] update the pinned vision hash ([#205962](https://github.com/pytorch/pytorch/pull/205962))
- Extend MPS merge rules ([#206289](https://github.com/pytorch/pytorch/pull/206289))
- [CI] Restore B200 Inductor benchmark coverage ([#205601](https://github.com/pytorch/pytorch/pull/205601))
- [CI] Cap redis below 8.2.0 ([#206270](https://github.com/pytorch/pytorch/pull/206270))
- Add thomasywang as a profiler codeowner ([#206497](https://github.com/pytorch/pytorch/pull/206497))
- Create an empty experimental workflow ([#206528](https://github.com/pytorch/pytorch/pull/206528))
- Add test_transformers.py to XPU merge rule ([#206418](https://github.com/pytorch/pytorch/pull/206418))
- [torchtitan hash update] update the pinned torchtitan hash ([#206166](https://github.com/pytorch/pytorch/pull/206166))
- [ROCm][CI] Run vec_test_all_types on ROCm ([#206477](https://github.com/pytorch/pytorch/pull/206477))
- [ROCm] Tighten the packed-atomic test and its test-only switch ([#206531](https://github.com/pytorch/pytorch/pull/206531))
- Update Metamates merge rule ([#206697](https://github.com/pytorch/pytorch/pull/206697))
- [torchtitan hash update] update the pinned torchtitan hash ([#206696](https://github.com/pytorch/pytorch/pull/206696))
- Install nccl-extensions 0.2.0 in CI and load its versioned libnccl_ep ([#204970](https://github.com/pytorch/pytorch/pull/204970))
- [xpu] Keep going after consistent failures on viable/strict runs ([#206208](https://github.com/pytorch/pytorch/pull/206208))
- Update Metamates merge rule ([#206838](https://github.com/pytorch/pytorch/pull/206838))
- [torchtitan hash update] update the pinned torchtitan hash ([#206837](https://github.com/pytorch/pytorch/pull/206837))
- [CI] Mirror nightly docker images to Hugging Face registry (experimental) ([#204685](https://github.com/pytorch/pytorch/pull/204685))
- [torchtitan hash update] update the pinned torchtitan hash ([#206934](https://github.com/pytorch/pytorch/pull/206934))
- [CI] Move experimental-arch docker images to their own workflow ([#194057](https://github.com/pytorch/pytorch/pull/194057))
- [torchtitan hash update] update the pinned torchtitan hash ([#207012](https://github.com/pytorch/pytorch/pull/207012))
- [torchtitan hash update] update the pinned torchtitan hash ([#207075](https://github.com/pytorch/pytorch/pull/207075))
- Port distributed issue triage to the pi agent harness ([#199588](https://github.com/pytorch/pytorch/pull/199588))
- Route distributed issues in first-pass triage and drop the second pass ([#203484](https://github.com/pytorch/pytorch/pull/203484))
### security
