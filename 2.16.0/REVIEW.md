# PyTorch 2.16.0 release notes: review guide

The release notes for 2.16.0 are drafted. `final.md` is the generated
whole; each area's worksheet in `todo/` is the part you edit. The draft is
AI-generated and needs a review by people who know each area.

**Deadline: Friday, December 11, 2026.** Areas still in `todo/` at the deadline ship as
drafted.

## How to review your area

1. Open your area's file in `2.16.0/todo/` (table below).
2. Fix what is wrong, resolve each `<!-- REVIEW: ... -->` comment, and check
   the BC-breaking and deprecation entries closely.
3. Move PRs that belong elsewhere to `2.16.0/miscategorized.md`.
4. `git mv` the file to `2.16.0/done/` and open a pull request. One
   approval merges it. Don't edit `final.md`; it is regenerated.

Editing in the browser works: open the file on GitHub, press `.` to start the
web editor, and use the Markdown preview.

## Areas

Suggested owners come from pytorch/pytorch's CODEOWNERS, matched against the
files each area's PRs changed; the number is how many of the area's PRs they
own. Where CODEOWNERS covers less than half of an area's PRs, the people who
approved the most of them are added, marked "approved".

| Area | Worksheet | PRs | REVIEW comments | BC/deprecation entries | Suggested owners |
|---|---|---|---|---|---|
| `accelerator` | [todo/result_accelerator.md](todo/result_accelerator.md) | 8 | 1 | 0 | @malfet (2), @gujinghui (1), @Isalia20 (1), @fffrog (3 approved), @can-gaa-hou (1 approved) |
| `aotdispatcher` | [todo/result_aotdispatcher.md](todo/result_aotdispatcher.md) | 11 | 0 | 0 | @aorenste (8), @bdhirsh (5), @bohnstingl (3) |
| `autograd_frontend` | [todo/result_autograd_frontend.md](todo/result_autograd_frontend.md) | 5 | 1 | 0 | @albanD (4), @soulitzer (4) |
| `build_frontend` | [todo/result_build_frontend.md](todo/result_build_frontend.md) | 17 | 3 | 0 | @atalman (2), @huydhn (2), @ezyang (1), @Skylion007 (5 approved), @eqy (2 approved) |
| `complex_frontend` | [todo/result_complex_frontend.md](todo/result_complex_frontend.md) | 5 | 0 | 0 | @amjames (4), @hameerabbasi (4), @albanD (1) |
| `composability` | [todo/result_composability.md](todo/result_composability.md) | 74 | 1 | 0 | @aorenste (28), @huydhn (18), @atalman (17), @ezyang (48 approved), @jansel (6 approved) |
| `cpp_frontend` | [todo/result_cpp_frontend.md](todo/result_cpp_frontend.md) | 57 | 1 | 4 | @janeyx99 (32), @Aidyn-A (5), @syed-ahmed (5) |
| `cpu (aarch64)` | [todo/result_cpu (aarch64).md](todo/result_cpu%20(aarch64).md) | 6 | 1 | 0 | @atalman (1), @huydhn (1), @ezyang (4 approved), @Skylion007 (2 approved) |
| `cpu (x86)` | [todo/result_cpu (x86).md](todo/result_cpu%20(x86).md) | 6 | 0 | 0 | @lezcano (1), @nikitaved (1), @ezyang (1 approved), @huydhn (1 approved) |
| `cuda` | [todo/result_cuda.md](todo/result_cuda.md) | 75 | 4 | 2 | @Aidyn-A (62), @syed-ahmed (62), @eqy (62) |
| `cudnn` | [todo/result_cudnn.md](todo/result_cudnn.md) | 7 | 0 | 0 | @Aidyn-A (4), @syed-ahmed (4), @eqy (4) |
| `dataloader_frontend` | [todo/result_dataloader_frontend.md](todo/result_dataloader_frontend.md) | 5 | 0 | 1 | @huydhn (2), @soulitzer (2), @gujinghui (2) |
| `distributed (c10d)` | [todo/result_distributed (c10d).md](todo/result_distributed%20(c10d).md) | 108 | 4 | 6 | @d4l3k (95), @kapilsh (88), @fduwjj (83) |
| `distributed (checkpoint)` | [todo/result_distributed (checkpoint).md](todo/result_distributed%20(checkpoint).md) | 17 | 1 | 0 | @atalman (2), @huydhn (2), @albanD (1), @ivy-zhou (4 approved), @fegin (3 approved) |
| `distributed (dtensor)` | [todo/result_distributed (dtensor).md](todo/result_distributed%20(dtensor).md) | 17 | 0 | 0 | @albanD (2), @jbschlosser (1), @soulitzer (1), @d4l3k (2 approved), @janeyx99 (1 approved) |
| `distributed (fsdp)` | [todo/result_distributed (fsdp).md](todo/result_distributed%20(fsdp).md) | 6 | 0 | 0 | @weifengpy (3), @albanD (1), @kapilsh (1) |
| `distributed (fsdp2)` | [todo/result_distributed (fsdp2).md](todo/result_distributed%20(fsdp2).md) | 18 | 0 | 0 | @weifengpy (18), @kapilsh (2), @d4l3k (2) |
| `distributed (rpc)` | [todo/result_distributed (rpc).md](todo/result_distributed%20(rpc).md) | 2 | 0 | 1 | @kapilsh (1), @weifengpy (1), @d4l3k (1) |
| `distributed (sharded)` | [todo/result_distributed (sharded).md](todo/result_distributed%20(sharded).md) | 4 | 1 | 1 | @weifengpy (2) |
| `distributed (torchelastic)` | [todo/result_distributed (torchelastic).md](todo/result_distributed%20(torchelastic).md) | 4 | 1 | 0 | @albanD (1), @kapilsh (1), @d4l3k (1), @fduwjj (1 approved) |
| `distributed` | [todo/result_distributed.md](todo/result_distributed.md) | 111 | 1 | 1 | @d4l3k (17), @kapilsh (16), @huydhn (16), @jeffdaily (21 approved), @fffrog (15 approved) |
| `dynamo` | [todo/result_dynamo.md](todo/result_dynamo.md) | 319 | 5 | 2 | @aorenste (21), @bohnstingl (15), @bdhirsh (4), @guilhermeleobas (57 approved), @williamwen42 (38 approved) |
| `export` | [todo/result_export.md](todo/result_export.md) | 23 | 0 | 1 | @avikchaudhuri (18), @angelayi (18), @tugsbayasgalan (18) |
| `foreach_frontend` | [todo/result_foreach_frontend.md](todo/result_foreach_frontend.md) | 8 | 0 | 0 | @janeyx99 (6), @Aidyn-A (3), @syed-ahmed (3) |
| `functorch` | [todo/result_functorch.md](todo/result_functorch.md) | 4 | 0 | 0 | @atalman (1), @huydhn (1), @fffrog (2 approved), @xuyun44 (2 approved) |
| `fx` | [todo/result_fx.md](todo/result_fx.md) | 40 | 2 | 2 | @laithsakka (10), @aorenste (7), @bdhirsh (1), @jansel (5 approved), @blaine-rister (5 approved) |
| `inductor (aoti)` | [todo/result_inductor (aoti).md](todo/result_inductor%20(aoti).md) | 57 | 1 | 1 | @janeyx99 (8), @atalman (7), @huydhn (7), @desertfire (20 approved), @joshuuuasu (8 approved) |
| `inductor` | [todo/result_inductor.md](todo/result_inductor.md) | 353 | 8 | 4 | @drisspg (20), @aorenste (11), @bohnstingl (9), @jansel (82 approved), @eellison (42 approved) |
| `jit` | [todo/result_jit.md](todo/result_jit.md) | 22 | 1 | 2 | @janeyx99 (2), @avikchaudhuri (1), @jathu (1), @ezyang (6 approved), @Skylion007 (3 approved) |
| `linalg_frontend` | [todo/result_linalg_frontend.md](todo/result_linalg_frontend.md) | 34 | 1 | 3 | @lezcano (28), @nikitaved (28), @Aidyn-A (16) |
| `mobile` | [todo/result_mobile.md](todo/result_mobile.md) | 7 | 0 | 0 | @atalman (1), @huydhn (1), @zklaus (1), @ngimel (2 approved), @Skylion007 (1 approved) |
| `mps` | [todo/result_mps.md](todo/result_mps.md) | 151 | 3 | 3 | @Isalia20 (135), @malfet (135), @albanD (6) |
| `nn_frontend` | [todo/result_nn_frontend.md](todo/result_nn_frontend.md) | 59 | 5 | 2 | @albanD (19), @Aidyn-A (18), @syed-ahmed (18) |
| `onnx` | [todo/result_onnx.md](todo/result_onnx.md) | 4 | 0 | 0 | @xadupre (4), @titaiwangms (4), @justinchuby (4) |
| `optim` | [todo/result_optim.md](todo/result_optim.md) | 7 | 0 | 2 | @albanD (6), @janeyx99 (6), @weifengpy (1) |
| `profiler` | [todo/result_profiler.md](todo/result_profiler.md) | 47 | 4 | 4 | @ryanzhang22 (39), @scotts (39), @albanD (5) |
| `python_frontend` | [todo/result_python_frontend.md](todo/result_python_frontend.md) | 49 | 1 | 6 | @Aidyn-A (10), @syed-ahmed (10), @eqy (10), @ezyang (5 approved), @jansel (5 approved) |
| `quantization` | [todo/result_quantization.md](todo/result_quantization.md) | 44 | 2 | 2 | @jerryzh168 (40), @jianyuh (16), @digantdesai (16) |
| `releng` | [todo/result_releng.md](todo/result_releng.md) | 320 | 6 | 2 | @huydhn (269), @atalman (213), @malfet (121) |
| `rocm` | [todo/result_rocm.md](todo/result_rocm.md) | 77 | 4 | 3 | @Aidyn-A (26), @syed-ahmed (26), @eqy (26) |
| `sparse_frontend` | [todo/result_sparse_frontend.md](todo/result_sparse_frontend.md) | 13 | 1 | 2 | @amjames (12), @nikitaved (12), @pearu (12) |
| `xpu` | [todo/result_xpu.md](todo/result_xpu.md) | 62 | 3 | 2 | @gujinghui (42), @EikanWang (42), @huydhn (4) |


## Open audit items

From [AUDIT.md](AUDIT.md) and the draft:

- Confirm whether `BackendBase` (#200689) still needs its entry in `test/allowlist_for_publicAPI.json` now that it is public and documented.
- Cherry-picks still pending on the release tracker: #206889, #208389 and #205828 (see [cherrypicks.md](cherrypicks.md)).
- The `torch.load` legacy-format BC entry (#204437) was cherry-picked after rc2 and could not be run; verify it on the next RC.
- 61 `<!-- REVIEW -->` comments remain in published entries; most ask for a check that needs a GPU, ROCm, XPU or macOS.
