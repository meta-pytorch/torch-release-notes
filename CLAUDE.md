# torch-release-notes

This repo tracks release notes worksheets for each PyTorch release.

## Repo Structure

```
<version>/           # e.g. 2.11.0/
  todo/              # worksheets not yet completed
    result_<area>.md # one file per functional area
  done/              # completed worksheets
    result_<area>.md
  miscategorized.md  # PRs that were put in the wrong area
  cherrypicks.md     # log of release-branch commits and where each went
  highlights.md      # Highlights section; merge.py puts it in final.md
  final.md           # generated release body; never hand-edit
final_template.md    # template for the merged final release notes
merge.py             # merges worksheets (-d todo -d done) into final.md
scripts/             # prefetch, split/merge, audit, owner, review-issue and check helpers
```

`todo/` holds drafted worksheets no owner has reviewed yet; `done/` holds
owner-reviewed ones. Both are published. Fix content in the worksheets and
regenerate `final.md` with merge.py.

Each release is reviewed on one GitHub issue in this repo, `[<version>]
Release notes review`, labeled `release-notes-review`. It tags area owners and
the authors of audit items.
Requests and questions go there, never in individual messages, and nobody
sends reminders.
Reviews are optional: the draft is publishable at all times, and nothing
waits for a reviewer.

