# PyTorch <version> release notes: review guide

The release notes for <version> are drafted. `final.md` is the generated
whole; each area's worksheet in `todo/` is the part you edit. The draft is
AI-generated and needs a review by people who know each area.

**Deadline: <deadline>.** Areas still in `todo/` at the deadline ship as
drafted.

## How to review your area

1. Open your area's file in `<version>/todo/` (table below).
2. Fix what is wrong, resolve each `<!-- REVIEW: ... -->` comment, and check
   the BC-breaking and deprecation entries closely.
3. Move PRs that belong elsewhere to `<version>/miscategorized.md`.
4. `git mv` the file to `<version>/done/` and open a pull request. One
   approval merges it. Don't edit `final.md`; it is regenerated.

Editing in the browser works: open the file on GitHub, press `.` to start the
web editor, and use the Markdown preview.

## Areas

Suggested owners come from pytorch/pytorch's CODEOWNERS, matched against the
files each area's PRs changed; the number is how many of the area's PRs they
own. Where CODEOWNERS covers less than half of an area's PRs, the people who
approved the most of them are added, marked "approved".

<owner table>

## Open audit items

From [AUDIT.md](AUDIT.md): <one line per item that needs a human>
