The draft release notes for PyTorch <version> are in [`<version>/`](<tree>) in this repository. An AI agent drafted every area's notes from the release's commits, and the draft can be published as it is. A review by people who know each area makes it better, so if you're tagged below, please review your area by **<deadline>** if you can. Reviews are optional: areas still in `todo/` then ship as drafted. Anyone who knows an area is welcome to review it.

## How to review

1. Open your area's worksheet from the table below.
2. Fix anything that's wrong and resolve each `<!-- REVIEW: ... -->` comment. Look hardest at BC-breaking changes and deprecations: each needs what changed, who is affected, how to migrate, and before/after code that was actually run.
3. Move PRs that belong to another area to [`<version>/miscategorized.md`](<miscategorized>).
4. Move the file from `todo/` to `done/` and open a pull request that mentions this issue. One approval merges it. Don't edit `final.md`; it's regenerated from the worksheets.

Ask questions here. If you can't review your area, say so here so someone else can take it.

## Areas

The counts aren't kept up to date. A worksheet moves from `todo/` to [`<version>/done/`](<tree>/done) once its area is reviewed, so its link may point to the old location.

<areas>

## Audit items

These come from the release's public API and BC-linter audits. Each asks the tagged person to act in pytorch/pytorch; the release notes don't depend on them. Reply here when one is done.

<audit items>

## Published notes

[`final.md`](<final>) is the release body, regenerated as worksheets change. BC-breaking changes, deprecations and new features link up to three PRs each and other entries link none, because GitHub links only the first 500 PR references in a release. `docs` and `not user facing` entries stay in the worksheets but aren't published.
