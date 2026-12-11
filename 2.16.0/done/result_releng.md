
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
   request that mentions the `[2.16.0] Release notes review` issue. One
   approving review is enough to merge. Ask questions on that issue.

Sections (keep all headings, even empty ones): bc breaking, deprecation, new
features, improvements, bug fixes, performance, docs, devs, not user facing,
security. Everything except "docs" and "not user facing" is published. If a
docs change tells users something they need to act on, put it in the section
for that change instead.

## releng
### bc breaking
- Windows CUDA wheels now load the CUDA runtime libraries from NVIDIA's PyPI packages instead of bundling them ([#194056](https://github.com/pytorch/pytorch/pull/194056), [#202589](https://github.com/pytorch/pytorch/pull/202589))

  The wheels no longer ship CUDA DLLs in `torch\lib`, which brings the Windows CUDA 13.2 wheel from about 2 GB down to about 540 MB. Like the Linux wheels, they depend on `cuda-toolkit`, `cuda-pathfinder`, `nvidia-cudnn-cu13` and `nvidia-cusparselt-cu13`, which `pip install` adds, and `import torch` loads the libraries through `cuda-pathfinder`. Installs that skip dependencies (`--no-deps`, or a copied `torch` wheel) warn `cuda-pathfinder is not installed or is unable to find DLLs; falling back to CUDA DLLs from the torch package.` or `cuda-pathfinder is unable to find <lib> lib in the current python environment or sys PATH variable`; install the dependencies too.

  Version 2.15:
  ```bash
  # The CUDA DLLs are bundled in the torch wheel, so it works on its own
  pip install --no-deps torch --index-url https://download.pytorch.org/whl/cu132
  ```

  Version 2.16:
  ```bash
  # Installs torch and the NVIDIA CUDA packages it loads
  pip install torch --index-url https://download.pytorch.org/whl/cu132
  ```
- ROCm wheels are built for ROCm 10.1 and 10.2; ROCm 7.14 and 10.0 wheels are no longer published ([#196753](https://github.com/pytorch/pytorch/pull/196753), [#200409](https://github.com/pytorch/pytorch/pull/200409), [#201967](https://github.com/pytorch/pytorch/pull/201967))

  Users on ROCm 7.14 or 10.0 should upgrade ROCm or stay on PyTorch 2.15. Nightlies add a `rocm-preview` index for AMD's preview ROCm SDK (Python 3.12+); releases do not.

  Version 2.15:
  ```bash
  pip install torch --index-url https://download.pytorch.org/whl/rocm7.14  # or rocm10.0
  ```

  Version 2.16:
  ```bash
  pip install torch --index-url https://download.pytorch.org/whl/rocm10.1  # or rocm10.2
  ```
- macOS wheels no longer include the TorchScript Metal and Core ML export paths ([#204481](https://github.com/pytorch/pytorch/pull/204481))

  `torch.utils.mobile_optimizer.optimize_for_mobile(..., backend="metal")`, which prepares TorchScript models for the legacy iOS Metal backend (not MPS), and lowering to the `coreml` backend with `torch._C._jit_to_backend` no longer work in the macOS wheels: the wheels are no longer built with `USE_PYTORCH_METAL_EXPORT` and `USE_COREML_DELEGATE`, so the `metal_prepack` operators and the Core ML preprocess are not registered. Both belong to the deprecated TorchScript and PyTorch Mobile stack, which ExecuTorch replaces. To keep using them, build PyTorch from source with `USE_PYTORCH_METAL_EXPORT=1` and `USE_COREML_DELEGATE=1`.

  Version 2.15:
  ```python
  >>> from torch.utils.mobile_optimizer import optimize_for_mobile
  >>> optimize_for_mobile(torch.jit.script(model), backend="metal")  # returns the optimized module
  ```

  Version 2.16:
  ```python
  >>> optimize_for_mobile(torch.jit.script(model), backend="metal")  # raises RuntimeError: the metal_prepack operators are not registered
  ```
  <!-- REVIEW: Not run (needs macOS). Confirm the exact error text, and that Core ML lowering fails the same way. -->
### deprecation
### new features
### improvements
- Add CUDA 13.5 (`cu135`) wheels and libtorch for Linux x86_64, Linux aarch64 and Windows, and CUDA 13.5 Docker images ([#204391](https://github.com/pytorch/pytorch/pull/204391), [#204828](https://github.com/pytorch/pytorch/pull/204828), [#205032](https://github.com/pytorch/pytorch/pull/205032), [#204535](https://github.com/pytorch/pytorch/pull/204535), [#203610](https://github.com/pytorch/pytorch/pull/203610), [#203611](https://github.com/pytorch/pytorch/pull/203611), [#203612](https://github.com/pytorch/pytorch/pull/203612), [#205742](https://github.com/pytorch/pytorch/pull/205742), [#204724](https://github.com/pytorch/pytorch/pull/204724))
- Upgrade cuDNN to 9.28.1 and NCCL to 2.32.3 in the CUDA wheels ([#204817](https://github.com/pytorch/pytorch/pull/204817), [#199979](https://github.com/pytorch/pytorch/pull/199979))
- Upgrade the XPU wheels to Intel Deep Learning Essentials 2026.2, OMIX 0.5.0 and `intel-pti` 1.2.1, and ship one `cp312-abi3` XPU Triton wheel for Python 3.12+ ([#202396](https://github.com/pytorch/pytorch/pull/202396), [#206796](https://github.com/pytorch/pytorch/pull/206796), [#205857](https://github.com/pytorch/pytorch/pull/205857))
- Build the Python 3.15 and 3.15t wheels against the final CPython 3.15 release ([#203429](https://github.com/pytorch/pytorch/pull/203429))
- Raise the minimum `typing-extensions` to 4.15.0 ([#186969](https://github.com/pytorch/pytorch/pull/186969))
- Shrink the CUDA wheels by compressing their ahead-of-time compiled CuTeDSL and Triton kernels ([#205671](https://github.com/pytorch/pytorch/pull/205671))
- Install torch's pinned dependencies as their own layer in the official Docker images, so pulling a newer nightly image re-downloads only the torch, torchvision and torchaudio layer when the pins have not changed: about 0.7 GB of the 3.6 GB CUDA 13.2 runtime image, instead of nearly all of it ([#203226](https://github.com/pytorch/pytorch/pull/203226))
### bug fixes
- Fix `pip check` rejecting `nvidia-cusparselt-cu13` after installing the Linux aarch64 CUDA wheels ([#202090](https://github.com/pytorch/pytorch/pull/202090))
- Fix wrong results from cuBLAS fixed-point emulated matmuls and cuBLASLt grouped GEMMs in the Linux CUDA 13.2 wheels by requiring cuBLAS 13.4.3.11, and update the CUDA 13.4 wheels to CUDA 13.4.3 ([#203545](https://github.com/pytorch/pytorch/pull/203545))
- Update MKL to 2026.2.0 in x86 wheels, fixing `torch.linalg.svd` raising `LinAlgError` on clustered singular values ([#203059](https://github.com/pytorch/pytorch/pull/203059))
### performance
- Build macOS wheels with oneDNN on Accelerate instead of NNPACK: CPU convolutions are about 2.6x and LSTMs up to 2x faster on Apple silicon ([#203227](https://github.com/pytorch/pytorch/pull/203227), [#204481](https://github.com/pytorch/pytorch/pull/204481))
### docs
- Remove the pre-review step from the PR lifecycle in `CONTRIBUTING.md` ([#204234](https://github.com/pytorch/pytorch/pull/204234))
### devs
- Require scikit-build-core 1.1.1; editable installs keep build artifacts in `build/install/<wheel tag>/` instead of re-zipping a wheel ([#200913](https://github.com/pytorch/pytorch/pull/200913))
- Let environment variables override `-D`, `pyproject.toml` and the CMake cache for every build option, including `BLAS` and `TORCH_CUDA_ARCH_LIST` ([#201666](https://github.com/pytorch/pytorch/pull/201666))
- Build oneDNN by default (`USE_MKLDNN=ON`) on all AArch64 CPUs, including Apple silicon ([#203582](https://github.com/pytorch/pytorch/pull/203582))
- Remove the `TH_BINARY_BUILD` environment variable from wheel builds ([#204482](https://github.com/pytorch/pytorch/pull/204482))
- Make downstream Linux wheel builds customizable via `repair_wheel.py` hooks and explicit `USE_MKLDNN`/`BLAS` settings, and keep their Triton dependency ([#201033](https://github.com/pytorch/pytorch/pull/201033), [#201021](https://github.com/pytorch/pytorch/pull/201021), [#201025](https://github.com/pytorch/pytorch/pull/201025))
- Move the Kineto sources from `third_party/kineto` into `torch/csrc/profiler/kineto` ([#201220](https://github.com/pytorch/pytorch/pull/201220))
### not user facing
- Support GitHub-native PR stacks in `@pytorchbot merge`, `revert` and `rebase`, and keep PR stacks under 10 PRs ([#199713](https://github.com/pytorch/pytorch/pull/199713), [#199714](https://github.com/pytorch/pytorch/pull/199714), [#199715](https://github.com/pytorch/pytorch/pull/199715), [#199716](https://github.com/pytorch/pytorch/pull/199716), [#199717](https://github.com/pytorch/pytorch/pull/199717), [#202800](https://github.com/pytorch/pytorch/pull/202800))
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
- Update the pinned vision hash ([#203135](https://github.com/pytorch/pytorch/pull/203135))
- Tell the author when a PR is too large for the automated PR review ([#203136](https://github.com/pytorch/pytorch/pull/203136))
- Update the pinned torchtitan hash ([#203134](https://github.com/pytorch/pytorch/pull/203134))
- Run transformer tests on RX7900 ([#203391](https://github.com/pytorch/pytorch/pull/203391))
- Accept the path-named docker-builds workflow in the merge bot's docker gate ([#203489](https://github.com/pytorch/pytorch/pull/203489))
- Add dsashidh and ayushsatyam146 to Dynamo merge rules ([#203419](https://github.com/pytorch/pytorch/pull/203419))
- Remove the duplicate compile-time autotune CI run ([#203624](https://github.com/pytorch/pytorch/pull/203624))
- Make the merge bot wait for every check of the PRs a stacked merge lands below the merged one ([#203691](https://github.com/pytorch/pytorch/pull/203691))
- Update Metamates merge rule ([#203708](https://github.com/pytorch/pytorch/pull/203708))
- Let meta-codesync start hardened automated re-reviews of co-dev PRs ([#203647](https://github.com/pytorch/pytorch/pull/203647))
- Move TestNestedTensorOpInfo to the periodic CI config ([#203064](https://github.com/pytorch/pytorch/pull/203064))
- Update timm to released v1.0.31 without import-time JIT interface ([#203783](https://github.com/pytorch/pytorch/pull/203783))
- Drop py3.11 dynamo_wrapped from pull, trunk already runs it ([#203768](https://github.com/pytorch/pytorch/pull/203768))
- Move py3.14 dynamo_wrapped from pull to trunk ([#203769](https://github.com/pytorch/pytorch/pull/203769))
- Withdraw the automated PR review's change requests when `no automated review` is added ([#203477](https://github.com/pytorch/pytorch/pull/203477))
- Move the LLM TD heuristic to the test-infra embedding code ([#203467](https://github.com/pytorch/pytorch/pull/203467))
- Update the pinned torchtitan hash ([#203707](https://github.com/pytorch/pytorch/pull/203707))
- Update Metamates merge rule ([#203880](https://github.com/pytorch/pytorch/pull/203880))
- Replace dynamo_wrapped in pull with 3.13 ([#203884](https://github.com/pytorch/pytorch/pull/203884))
- Update the pinned torchtitan hash ([#203944](https://github.com/pytorch/pytorch/pull/203944))
- Fix the vLLM wheel build after vLLM moved use_existing_torch.py to tools/ ([#203960](https://github.com/pytorch/pytorch/pull/203960))
- Run Lint's collect_env jobs on ubuntu-24.04 ([#203982](https://github.com/pytorch/pytorch/pull/203982))
- Update Metamates merge rule ([#203997](https://github.com/pytorch/pytorch/pull/203997))
- Make the merge bot wait, bounded, for a failed job's classification that is still on the way ([#203462](https://github.com/pytorch/pytorch/pull/203462))
- Update the pinned torchtitan hash ([#203996](https://github.com/pytorch/pytorch/pull/203996))
- Move crossref tests from pull to periodic ([#203396](https://github.com/pytorch/pytorch/pull/203396))
- Keep base branches of open PRs in delete_old_branches.py ([#204268](https://github.com/pytorch/pytorch/pull/204268))
- Record wheel sizes of Linux CI builds ([#204162](https://github.com/pytorch/pytorch/pull/204162))
- Skip GENERIC test classes on CUDA and ROCm jobs ([#203696](https://github.com/pytorch/pytorch/pull/203696))
- Update Metamates merge rule ([#204331](https://github.com/pytorch/pytorch/pull/204331))
- Update the ROCm preview CI wheel to 10.3.0a20261110 ([#202821](https://github.com/pytorch/pytorch/pull/202821))
- Update the XPU not-applicable test files in XPU_BLOCKLIST ([#196950](https://github.com/pytorch/pytorch/pull/196950))
- Bump requests pin in filter-test-configs and upload-utilization-stats to 2.32.5 ([#204473](https://github.com/pytorch/pytorch/pull/204473))
- Update Metamates merge rule ([#204526](https://github.com/pytorch/pytorch/pull/204526))
- Update the pinned torchtitan hash ([#204332](https://github.com/pytorch/pytorch/pull/204332))
- Add RBLN-SW/torch-rbln to CRCR allowlist as L1 ([#193925](https://github.com/pytorch/pytorch/pull/193925))
- Use ECR for ciflow/binaries when the PR has a ciflow/docker run ([#204497](https://github.com/pytorch/pytorch/pull/204497))
- Check mergeability of GitHub-native stacks ([#204314](https://github.com/pytorch/pytorch/pull/204314))
- apply-lint: tell authors when the lint commit breaks a GitHub stack ([#204306](https://github.com/pytorch/pytorch/pull/204306))
- Run rocm-rx7900 tests as job pods without Docker-in-Docker ([#202786](https://github.com/pytorch/pytorch/pull/202786))
- Let a maintainer's thumbs-down settle an earlier automated PR review finding ([#204550](https://github.com/pytorch/pytorch/pull/204550))
- Use a dedicated GitHub App token instead of GITHUB_TOKEN in the CI advisor ([#204662](https://github.com/pytorch/pytorch/pull/204662))
- Update Metamates merge rule ([#204872](https://github.com/pytorch/pytorch/pull/204872))
- Update the pinned torchtitan hash ([#204674](https://github.com/pytorch/pytorch/pull/204674))
- Update the pinned torchtitan hash ([#204949](https://github.com/pytorch/pytorch/pull/204949))
- Update the pinned torchtitan hash ([#205072](https://github.com/pytorch/pytorch/pull/205072))
- Write and upload XPU test run reports ([#204848](https://github.com/pytorch/pytorch/pull/204848))
- Extract runtime path and dependency copying helpers for Linux wheels ([#201028](https://github.com/pytorch/pytorch/pull/201028))
- Remove the unused get_workflow_conclusion job from upload-test-stats ([#204840](https://github.com/pytorch/pytorch/pull/204840))
- Take the job id from job.check_run_id instead of the GitHub API ([#204839](https://github.com/pytorch/pytorch/pull/204839))
- Pin helion to 1.5.2 in docker images ([#205187](https://github.com/pytorch/pytorch/pull/205187))
- Add ROCm/pytorch-windows-ci to CRCR allowlist as L1. ([#204846](https://github.com/pytorch/pytorch/pull/204846))
- Remove redundant libgomp NEEDED replacement ([#201032](https://github.com/pytorch/pytorch/pull/201032))
- Hardened PR review: read with a dedicated App token in prepare ([#205406](https://github.com/pytorch/pytorch/pull/205406))
- Update Metamates merge rule ([#205417](https://github.com/pytorch/pytorch/pull/205417))
- Reduce noble-xpu CI image size by ~28GB ([#205281](https://github.com/pytorch/pytorch/pull/205281))
- Revive the merge bot's test_merge_ghstack_into and delete the dead test_gql_retrieve_checksuites ([#203140](https://github.com/pytorch/pytorch/pull/203140))
- Support daily periodic tests with @periodic(hours=24) ([#203471](https://github.com/pytorch/pytorch/pull/203471))
- Add timeouts to the macOS build job ([#205598](https://github.com/pytorch/pytorch/pull/205598))
- Update Metamates merge rule ([#205599](https://github.com/pytorch/pytorch/pull/205599))
- Run the FA3 wheel upload in a dedicated environment with approval and an artifact preview ([#205576](https://github.com/pytorch/pytorch/pull/205576))
- Hard-code MI350 runner labels (mi350.N and mi350.dpx.N) ([#203654](https://github.com/pytorch/pytorch/pull/203654))
- Add label_parents to OWNERSHIP.yaml and generate label_to_label.yml rules from it ([#205734](https://github.com/pytorch/pytorch/pull/205734))
- Remove the ROCm DMA copy size workaround from CI ([#205736](https://github.com/pytorch/pytorch/pull/205736))
- Test that the merge bot's lower stacked PRs skip the same checks as the top PR ([#205625](https://github.com/pytorch/pytorch/pull/205625))
- Update Metamates merge rule ([#205778](https://github.com/pytorch/pytorch/pull/205778))
- Run both automated PR review stages with claude-code-action's base-action ([#205735](https://github.com/pytorch/pytorch/pull/205735))
- Update the pinned torchtitan hash ([#205416](https://github.com/pytorch/pytorch/pull/205416))
- Update the pinned audio hash ([#205777](https://github.com/pytorch/pytorch/pull/205777))
- Add versi379/pytorch-tccl-ci to the L2 allowlist (TCCL CI for MPS) ([#205400](https://github.com/pytorch/pytorch/pull/205400))
- Run auto PR triage on every PR, not only `open source` ones ([#205753](https://github.com/pytorch/pytorch/pull/205753))
- Test manywheel binaries in the ECR builder image ([#199932](https://github.com/pytorch/pytorch/pull/199932))
- Run the merge bot's helper scripts from a copy staged at checkout ([#205960](https://github.com/pytorch/pytorch/pull/205960))
- Allow Click 8.4.2+ in TorchTitan tests ([#205878](https://github.com/pytorch/pytorch/pull/205878))
- Update the pinned torchtitan hash ([#205963](https://github.com/pytorch/pytorch/pull/205963))
- Update the pinned torchtitan hash ([#206041](https://github.com/pytorch/pytorch/pull/206041))
- Update the pinned vision hash ([#205962](https://github.com/pytorch/pytorch/pull/205962))
- Extend MPS merge rules ([#206289](https://github.com/pytorch/pytorch/pull/206289))
- Restore B200 Inductor benchmark coverage ([#205601](https://github.com/pytorch/pytorch/pull/205601))
- Cap redis below 8.2.0 ([#206270](https://github.com/pytorch/pytorch/pull/206270))
- Add thomasywang as a profiler codeowner ([#206497](https://github.com/pytorch/pytorch/pull/206497))
- Create an empty experimental workflow ([#206528](https://github.com/pytorch/pytorch/pull/206528))
- Add test_transformers.py to XPU merge rule ([#206418](https://github.com/pytorch/pytorch/pull/206418))
- Update the pinned torchtitan hash ([#206166](https://github.com/pytorch/pytorch/pull/206166))
- Run vec_test_all_types on ROCm ([#206477](https://github.com/pytorch/pytorch/pull/206477))
- Tighten the packed-atomic test and its test-only switch ([#206531](https://github.com/pytorch/pytorch/pull/206531))
- Update Metamates merge rule ([#206697](https://github.com/pytorch/pytorch/pull/206697))
- Update the pinned torchtitan hash ([#206696](https://github.com/pytorch/pytorch/pull/206696))
- Install nccl-extensions 0.2.0 in CI and load its versioned libnccl_ep ([#204970](https://github.com/pytorch/pytorch/pull/204970))
- Keep going after consistent failures on viable/strict runs ([#206208](https://github.com/pytorch/pytorch/pull/206208))
- Update Metamates merge rule ([#206838](https://github.com/pytorch/pytorch/pull/206838))
- Update the pinned torchtitan hash ([#206837](https://github.com/pytorch/pytorch/pull/206837))
- Mirror nightly docker images to Hugging Face registry (experimental) ([#204685](https://github.com/pytorch/pytorch/pull/204685))
- Update the pinned torchtitan hash ([#206934](https://github.com/pytorch/pytorch/pull/206934))
- Move experimental-arch docker images to their own workflow ([#194057](https://github.com/pytorch/pytorch/pull/194057))
- Update the pinned torchtitan hash ([#207012](https://github.com/pytorch/pytorch/pull/207012))
- Update the pinned torchtitan hash ([#207075](https://github.com/pytorch/pytorch/pull/207075))
- Port distributed issue triage to the pi agent harness ([#199588](https://github.com/pytorch/pytorch/pull/199588))
- Route distributed issues in first-pass triage and drop the second pass ([#203484](https://github.com/pytorch/pytorch/pull/203484))
- Add GB300 smoke tests on CUDA 13.4 to CI ([#200639](https://github.com/pytorch/pytorch/pull/200639))
- Run the grouped mm operator microbenchmarks on B200 in CI ([#204487](https://github.com/pytorch/pytorch/pull/204487))
- Revert the CI abort for ghstacks deeper than 10 PRs ([#203699](https://github.com/pytorch/pytorch/pull/203699))
### security
