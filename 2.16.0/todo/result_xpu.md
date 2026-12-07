
# Release notes worksheet: xpu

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

## xpu
### bc breaking
### deprecation
### new features
### improvements
### bug fixes
### performance
### docs
### devs
### Untopiced
- [xpu] Make telemetry API to match sycl device order via uuid ([#198400](https://github.com/pytorch/pytorch/pull/198400))
- [xpu] Adjust sample interval to 100ms according to spec for telemtry API ([#198401](https://github.com/pytorch/pytorch/pull/198401))
- Add XPU IPC support for c10::Event ([#193165](https://github.com/pytorch/pytorch/pull/193165))
- [xpu][2/2] Support IPC for expandable segment on API level ([#201041](https://github.com/pytorch/pytorch/pull/201041))
- [xpu] Fix deprecated message for IPC on 2026.2 on XPU ([#202208](https://github.com/pytorch/pytorch/pull/202208))
- [xpu] Fix LOW priority XPU streams failing with "Unrecognized stream" ([#204552](https://github.com/pytorch/pytorch/pull/204552))
- [XPU] Track XPU graph memory pools and RNG state by capture ID ([#190988](https://github.com/pytorch/pytorch/pull/190988))
- [xpu] Fix out-of-bounds oendnn stream pool index for high-priority XPU streams ([#204563](https://github.com/pytorch/pytorch/pull/204563))
- [xpu] Fix the memory headroom for iGPU ([#204780](https://github.com/pytorch/pytorch/pull/204780))
- [XPU] Use a fake device guard under `FakeTensorMode` when no XPU device is available. ([#204255](https://github.com/pytorch/pytorch/pull/204255))
- Introduce c10::xpu::memcpy_sync ([#206217](https://github.com/pytorch/pytorch/pull/206217))
- [xpu] Introduce pin_memory&unpin_memory on XPU ([#195819](https://github.com/pytorch/pytorch/pull/195819))
- [xpu] Fix from_blob on pinned host memory ([#206921](https://github.com/pytorch/pytorch/pull/206921))
- Fix FlexAttention backward on XPU when autocast receives mixed Q/K/V … ([#200594](https://github.com/pytorch/pytorch/pull/200594))
### not user facing
- xpu: support dpclang++ in cpp_extension SYCL builds ([#203068](https://github.com/pytorch/pytorch/pull/203068))
### security
