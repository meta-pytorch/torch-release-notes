---
name: draft-release-notes
description: Produce the complete first draft of the release notes for a PyTorch minor release (X.Y.0) in one run - commit list, every area worksheet drafted, cherry-picks, API and BC audits, a proposed Highlights section, final.md, and a review issue that tags each area's suggested owners - so devs only have to review and fix it through PRs, and nobody has to be messaged individually. Also refreshes a draft with new cherry-picks and owners' changes when the owner wants (optional, since finalizing refreshes first), and prepares the publish-ready GitHub release body. Use when the release-notes owner says "draft the 2.16 release notes", "/draft-release-notes 2.16.0", "refresh the release notes draft", or "finalize the release notes".
---

# Draft PyTorch Release Notes

One command turns a cut release branch into a reviewable draft of the whole
release notes. It runs the existing single-step skills as phases and adds the
glue they lack: input discovery, parallel drafting, audits, owner suggestions
and a regenerable `final.md`.

```
/draft-release-notes <version> [--refresh | --finalize]
```

- no flag: build the draft from scratch (phases 0-9)
- `--refresh` (optional): add new cherry-picks, route PRs owners moved to `miscategorized.md`, regenerate `final.md` and re-run the checks (see "Refresh")
- `--finalize`: produce the publish-ready release body (see "Finalize")

## How the process works

1. The release-notes owner runs this skill. It drafts `<version>/` in one PR,
   which the owner reviews and merges.
2. The owner opens the review issue this skill writes, labeled
   `release-notes-review`. It lists every area's
   worksheet, tags its suggested owners, and lists the audit items, tagging the
   PR authors who need to act. Every request, question and reminder goes on
   that issue: the owner never messages anyone individually. One short
   announcement, posted everywhere the release notes are announced, points to
   the issue.
3. Devs who choose to review their area's worksheet in `<version>/todo/` fix it, resolve every
   `<!-- REVIEW: ... -->` marker, move the file to `<version>/done/`, and open a
   PR that mentions the issue. `todo/` means "drafted, not yet reviewed by an
   owner"; `done/` means "owner reviewed". `final.md` is always generated from
   both, so the notes are complete even for areas nobody reviews.
4. The owner runs `--finalize` before release day; it refreshes first. During
   the review window the owner may also run `--refresh`, for example once or
   twice, to keep `final.md` on `main` current and catch size problems early,
   but nothing needs a refresh after each PR. The issue's table is a snapshot
   from when it opened; nobody keeps it up to date.

**The draft is publishable at all times, and human review is optional.** Every
review request, whether to area owners, to the authors of audit items, or for
the final review, is a request, never a gate. Nothing in this process waits
for a reviewer: `--finalize` always produces a publishable release body from
whatever is on `main`. So write every entry to be published as drafted. A
`<!-- REVIEW: ... -->` comment only says what a reviewer could check, and the
publish render drops it.

The per-area worksheets are the source of truth. Never hand-edit `final.md`:
put every fix in a worksheet (or `highlights.md`) and regenerate.

There is one `final.md`, and it is the release body: the same entries, with
the same capped PR links, as what gets published. During review merge.py
writes the links as `[#N](url)`, because GitHub doesn't turn `#N` into a link
in repository files. `--finalize` regenerates it with `merge.py --publish`,
which writes the links as `#N` and drops REVIEW comments and the AI-generated
Highlights banner; that is the text pasted into the GitHub release.

## Ground rules

- Read and follow these skills; this one only adds what they lack:
  `gen-commitlist`, `gen-release-notes` (entry format, categories, verification
  rules), `categorize-miscategorized`, `process-cherry-picks`, `gen-final-notes`
  (verification and copy-edit rules). Where this skill differs, this skill wins.
- Public GitHub writes need the user's explicit OK for that exact action:
  pushing a branch, opening or editing a PR or issue, commenting. Open PRs as
  drafts.
- Nobody is messaged individually, by the owner or by you. Every request,
  question and reminder goes on the release's review issue, tagging the people
  concerned: area owners, PR authors, the final reviewer. Write issue bodies,
  comments and posts for the owner to approve; never post them on your own. In
  that issue, refer to pytorch PRs as `pytorch/pytorch#N`: a bare `#N` links to
  this repository.
- Keeping the notes within GitHub's limits is the release-notes owner's job,
  done with you, never a reviewer's: nothing blocks an owner's PR for size.
  When `merge.py` reports that the release body is over a limit, tighten and
  group entries in the worksheets, largest areas first, and regenerate.
- Never make the notes depend on a reviewer. Write each entry so it can be
  published as drafted, mark what you could not verify with a REVIEW comment
  instead of leaving the entry unfinished, and never make a step wait for a
  review or an answer. (The owner's OK for GitHub writes, above, is about
  posting, not about content.)
- Mark AI-written prose that a human has not reviewed: the PR description says
  the draft is AI-generated, and `highlights.md` starts with the AI-generated
  banner (Phase 6). The banner is for reviewers; `merge.py --publish` drops it.
- Work on a named local branch (`relnotes-<version>`), never on `main`.
- Entries describe what OSS users see. Keep internal names out (see
  `gen-release-notes` "Formatting standards").

## Phase 0: Inputs and preflight

Collect and confirm these once, then run to the end without further questions
unless something fails.

| Input | How to find it |
|---|---|
| `VERSION` | argument, `X.Y.0` |
| `BASE` | `vX.(Y-1).0` (its patch releases share the same merge-base) |
| `ENDPOINT` | head of `origin/orig/release/X.Y`, the commit the branch was cut at. Commits after it arrive as cherry-picks (Phase 4). |
| `PREV_TRACKER` | the `[v.X.(Y-1).0] Release Tracker` issue (Phase 1 removes commits it cherry-picked into the previous release) |
| `TRACKER` | the `[v.X.Y.0] Release Tracker` issue (Phase 4) |
| `PYTORCH` | a pytorch/pytorch checkout (ask if none is obvious) |
| `DEADLINE` | the review deadline for area owners (ask; leave about a week before the tracker's "external-facing content finalized" date) |

```bash
# Fetch only these refs: --tags also pulls pytorch's moving ciflow/* and
# viable/* tags, and one refused tag update makes the whole fetch exit 1.
git -C "$PYTORCH" fetch --no-tags origin \
  "+refs/heads/orig/release/X.Y:refs/remotes/origin/orig/release/X.Y" \
  "+refs/heads/release/X.Y:refs/remotes/origin/release/X.Y" \
  "+refs/heads/orig/release/X.(Y-1):refs/remotes/origin/orig/release/X.(Y-1)" \
  "+refs/heads/release/X.(Y-1):refs/remotes/origin/release/X.(Y-1)" \
  "+refs/tags/vX.(Y-1).0:refs/tags/vX.(Y-1).0" \
  "+refs/tags/vX.Y.0-rc*:refs/tags/vX.Y.0-rc*"
gh issue list --repo pytorch/pytorch --state all --search '"Release Tracker" in:title' --limit 10 --json number,title
```

Pick the trackers whose titles match `[v.X.Y.0]` / `[vX.Y.0]` exactly; if
either is missing or ambiguous, ask.

Preflight, failing fast with the fix:
- `gh auth status` works. Export `GITHUB_TOKEN=$(gh auth token)` for the
  pytorch scripts.
- Python has `requests` and `marko` (`PyGithub` and `tqdm` for the pytorch
  scripts). Use the project's environment; if none has them, ask before
  creating one.
- `<VERSION>/` does not exist yet. If it does, ask whether to `--refresh` instead.
- Two throwaway environments for checking BC and deprecation examples: CPU
  wheels of the previous release
  (`pip install torch==X.(Y-1).0 --index-url https://download.pytorch.org/whl/cpu`)
  and of the latest RC (`pip install --pre torch==X.Y.0 --index-url https://download.pytorch.org/whl/test/cpu`).
  Export their interpreters as `OLD_PY` and `NEW_PY`. If wheels can't be
  installed, continue and say so in the report; entries stay marked for owners.

Show the inputs and `git rev-list --count $(git merge-base BASE ENDPOINT)..ENDPOINT`,
and get one confirmation.

## Phase 1: Commit list and worksheets

Follow `gen-commitlist` Steps 2-6 with these changes:

1. Prefill the commit cache first; it makes `--create_new` take seconds instead of 30-40 minutes:
   ```bash
   python3 scripts/prefetch_commit_data.py --pytorch-repo "$PYTORCH" "$BASE" "$ENDPOINT"
   (cd "$PYTORCH/scripts/release_notes" && python commitlist.py --create_new "tags/$BASE" "$ENDPOINT")
   ```
2. Remove `PREV_TRACKER`'s cherry-picks and export from the cleaned list
   (`gen-commitlist` Steps 3 and 5). Cross-check the removals against the
   `(cherry picked from commit <sha>)` trailers on
   `origin/orig/release/X.(Y-1)..vX.(Y-1).0`: every trailer's trunk commit that
   is in the range must be gone. Release-branch reverts of trunk changes are
   not removals: those changes ship for the first time in this release.
3. Land the worksheets (`gen-commitlist` Step 6). Keep `result_Uncategorized.md`
   and `result_skip.md` in `todo/`: Phase 2 empties them.
4. Replace each worksheet's preamble (everything before `## <area>`) with the
   reviewer preamble in [templates/worksheet-preamble.md](templates/worksheet-preamble.md),
   filling in `<area>` and `<version>`.
5. Commit: `[X.Y] Generate release notes worksheets from commitlist`.

## Phase 2: Draft every area in parallel

Split worksheets with more than about 150 PRs (typically `skip`, `inductor`,
`releng`, `dynamo`, `distributed`) into slices of 120-150 PRs:

```bash
python3 scripts/worksheet_parts.py split "$VERSION/todo/result_inductor.md" 3   # -> $VERSION/.parts/inductor-{1,2,3}.md
```

Launch one subagent per slice or worksheet (small worksheets can share one
subagent), about 8 at a time, each with this brief:

> Draft `<file>` by following `gen-release-notes` Steps 1, 3 and 4 for this one
> file, with these changes:
> - Do not touch `miscategorized.md` or any other file. Write PRs that belong
>   to another area to `<version>/.routing/<your id>.md` as
>   `- <entry text> ([#N](https://github.com/pytorch/pytorch/pull/N)) (target: <area>, section: <section>, reason: <label or evidence>)`.
> - Leave the file where it is (`todo/` or `.parts/`).
> - Keep PRs reverted before the branch cut, and revert commits, under
>   `### not user facing` with a short note (for example "reverted by #N
>   before the cut"), so the Phase 5 coverage check accounts for every commit.
> - When an entry groups several PRs, list all of them, most representative
>   first (the published notes keep at most the first three, and only for
>   bc breaking, deprecation and new features).
> - When a PR's description has text written for the release notes, copy it
>   as-is instead of summarizing it ("Prefer the author's release-notes text"
>   in `gen-release-notes`). Whether it is release-notes-ready is your call.
> - Every entry must be publishable as written, because nobody has to review
>   it. Where you are not sure (placement, user impact, a claim you could not
>   verify, a BC example you could not run), keep your best publishable draft
>   and add an HTML comment on the line after the entry:
>   `<!-- REVIEW: <one sentence on what the owner should check> -->`.
> - Run BC-breaking and deprecation examples with `$OLD_PY` and `$NEW_PY`
>   and correct the entry to match what ran.
> - Report: PR count, entries per section, REVIEW markers, routed PRs.

Slices of `result_skip.md` and `result_Uncategorized.md` get a routing-only
brief: user-facing PRs go to `.routing/` with full entries, everything else
stays under `### not user facing`. In 2.15 the skip review found 118
user-facing PRs, 3 of them BC-breaking.

Subagents may run in parallel because each writes only its own file and its
own routing file. When all are done, merge slices back:

```bash
python3 scripts/worksheet_parts.py merge "$VERSION/todo/result_inductor.md"
```

## Phase 3: Route misplaced PRs

Merge all `.routing/*.md` into `miscategorized.md`, then follow
`categorize-miscategorized` to move every HIGH and MEDIUM confidence entry into
its target worksheet, written to the same standard as Phase 2. Leave LOW
confidence entries in `miscategorized.md` with their suggestion. Delete
`.routing/` and `.parts/`. Commit: `[X.Y] Draft every area's release notes`.

## Phase 4: Cherry-picks

Follow `process-cherry-picks` with `TRACKER`, changed to match 2.15 practice:
add each merged, user-facing cherry-pick to its **area worksheet** (cite the
original PR on main, found through the `cherry picked from commit` trailer,
and copy release-notes-ready text from its description as-is, as in Phase 2),
remove entries for changes reverted on the branch, and log every release-branch
commit and where it went in `<version>/cherrypicks.md`. Release-only, CI, pin
and test changes go under "not user facing" in the log only. Commit.

## Phase 5: Audits

The runbook's public API and BC audits. Their reports go to a scratch
directory outside the repo; nothing from this phase is committed except
worksheet changes.

```bash
SCRATCH=$(mktemp -d)
python3 scripts/audit_release.py "$VERSION" --pytorch-repo "$PYTORCH" \
    --base "$BASE" --release "origin/release/X.Y" -o "$SCRATCH/audit.md"
python3 scripts/check_release_branch_coverage.py "$VERSION" --pytorch-repo "$PYTORCH" > "$SCRATCH/coverage.txt"
```

Resolve in the worksheets everything you can:
- A PR with a BC-linter suppression or a BC-breaking label that isn't in a
  `bc breaking` section: read its diff, then write the BC entry (with a REVIEW
  comment if unsure), or confirm it isn't BC-breaking (private API, reverted,
  opt-in, no behavior change).
- Coverage gaps: every effective commit on the release branch must appear in a
  worksheet, under `### not user facing` if nowhere else. Re-run the coverage
  script until it exits 0.

Anything that needs a person to change pytorch/pytorch or to confirm a fact
becomes an audit item for the review issue. Write each as one checklist line
in `$SCRATCH/audit-items.md` that tags the PR's author (the audit report names
them) and says exactly what is needed:

```markdown
- [ ] @author: pytorch/pytorch#N adds `torch.foo` to `test/allowlist_for_publicAPI.json`, but `torch.foo` isn't documented. Please document it, with a cherry-pick to release/X.Y, or explain here why it's exempt.
```

Typical items: a new public API that is undocumented or allowlisted, an
allowlist entry that may no longer be needed, and a BC break you can't describe
with confidence. Commit the worksheet changes.

## Phase 6: Highlights proposal

Write `<version>/highlights.md`, which `merge.py` places under `# Highlights`.
Start it with this banner, verbatim:

```markdown
> **AI-generated proposal.** Drafted from this release's New Features entries. Edit it or replace it with the release blog's highlights; if nobody does, it is published as is, without this line.
```

Reviewing it is optional, like every review: `merge.py --publish` drops the
banner and keeps the list.

Then a Markdown bullet list of 8-12 one-line highlights, each led by a bold
phrase, chosen from the drafted `### new features` and the largest
`### improvements` themes. Use Markdown only: no HTML tables or tags (prior
releases used a `<table>`, which forces `<code>` and `<strong>` because GitHub
does not render Markdown inside HTML blocks). Use a release blog draft as a
source if one exists (for example `<version>/blog-draft.md` or the
`release-blog-features` skill's output), but only for changes that are in this
release's worksheets. End each highlight with links to its key PRs (one to
four), in the same `([#N](https://github.com/pytorch/pytorch/pull/N))` form as
other entries, so reviewers can check it.

## Phase 7: Polish, merge and check

1. Apply `gen-final-notes` Steps 3 and 4 (verify BC, deprecation and new-feature
   entries against their PRs; copy-edit; group related PRs) to the
   **worksheets**, not to `final.md`. Entries copied from an author's
   release-notes text keep its wording: polish them only as `gen-release-notes`
   allows for copied text, and shorten other entries first when the notes need
   to fit GitHub's limits. Fan out read-only reviewers per worksheet
   group; apply edits serially.
2. Generate:
   ```bash
   python merge.py -d "$VERSION/todo" -d "$VERSION/done" -o "$VERSION/final.md"
   ```
   If it fails with `no nice name for <area>`, add the area to
   `module_name_mapping` in `merge.py`.

   It also fails, after writing `final.md`, when the release body as
   `--publish` writes it would exceed GitHub's limits: 125,000 characters, or
   500 PR references (only that many become links). The error lists the
   largest areas. Reduce the size with the owner: tighten and group entries in
   those worksheets (owner-reviewed ones in `done/` included, keeping their
   substance), never in `final.md`, and regenerate until it passes. The first
   draft's polish pass does this with per-area budgets.
3. Check, and fix the worksheets until all pass:
   ```bash
   python3 scripts/check_notes.py "$VERSION"
   ```
   It reconciles the worksheets with `final.md` (entry counts per category,
   and the PR links merge.py keeps), checks headings outside code fences,
   unbalanced backticks and leftover `### Untopiced` entries, and checks the
   published body (with `#N` links) against GitHub's limits: 125,000
   characters and 500 PR references, the most GitHub renders as links.
   merge.py keeps at most three PR links per `bc breaking`, `deprecation` and
   `new features` entry and none elsewhere, so it matters which PR is listed
   first in each worksheet entry.
4. Commit: `[X.Y] Generate final.md for review`.

## Phase 8: Review issue and announcement

Write the review issue's body outside the repo:

```bash
python3 scripts/review_issue.py "$VERSION" --pytorch-repo "$PYTORCH" \
    --deadline "$DEADLINE" --audit-items "$SCRATCH/audit-items.md" > "$SCRATCH/review-issue.md"
```

It lists every area with published entries: its worksheet, REVIEW comments and
BC entries, and up to three suggested owners, tagged. The table is a snapshot
for reviewers; nobody updates it after the issue opens. Owners are
the people tied to the most of the area's published PRs, as owner of a PR's
label in pytorch/pytorch's OWNERSHIP.yaml, as an approver, or as a CODEOWNERS
owner of its files (`scripts/suggest_owners.py`). Then come the audit items. The
body's text is in [templates/review-issue.md](templates/review-issue.md).

Write the announcement from
[templates/announcement.md](templates/announcement.md) to
`$SCRATCH/announcement.md`. The same text is used everywhere the release notes
are announced; it only points to the issue and tags nobody.

## Phase 9: Hand off

Report to the owner: inputs used, commit count, entries per section, REVIEW
comments, the audit items, and anything skipped (unrunnable BC examples,
unmerged cherry-picks, LOW-confidence routing). Show the issue body and the
announcement. Then, each step only with the owner's OK:

1. Push `relnotes-<version>` and open a draft PR. Its description lists the
   phases run and the numbers above, and says the content is AI-generated and
   awaiting review. The owner reviews and merges it; the issue links to
   worksheets on `main`, so it comes first.
2. Open the issue with the `release-notes-review` label and with every
   @-mention already in the body. Anyone added later is tagged in a comment.
   ```bash
   gh issue create --repo meta-pytorch/torch-release-notes --label release-notes-review \
       --title "[$VERSION] Release notes review" --body-file "$SCRATCH/review-issue.md"
   ```
   The label marks every release's review issue, and refresh finds the issue
   by it. If `gh` reports that the label doesn't exist, create it once:
   `gh label create release-notes-review --repo meta-pytorch/torch-release-notes --description "A release's release-notes review issue"`.
3. The owner posts the announcement everywhere the release notes are
   announced, with the issue link filled in.

## Refresh (`--refresh`)

Optional. Run it when the owner wants `final.md` on `main` current, newly
merged cherry-picks added, or an early check against GitHub's limits, for
example once or twice during the review window. Skipping it never blocks
publishing, because `--finalize` refreshes first. Never overwrite human edits:
an entry a dev changed stays as they wrote it.

1. `git pull`; re-run Phase 4 for cherry-picks not yet in `cherrypicks.md`.
2. Re-run Phase 3 for anything devs added to `miscategorized.md`.
3. Re-run Phase 5. A new audit item goes on the issue as a comment that tags
   the PR's author. Then re-run Phase 7 steps 2-3.
4. Optionally, in the last days before the deadline, write a comment that tags
   the owners of areas still in `todo/`, as a request like every other. Don't
   edit the issue's body: its table is a snapshot, not a status tracker.
   ```bash
   N=$(gh issue list --repo meta-pytorch/torch-release-notes --state all --label release-notes-review \
       --search "[$VERSION] Release notes review in:title" --json number -q '.[0].number')
   python3 scripts/review_issue.py "$VERSION" --pytorch-repo "$PYTORCH" \
       --reminder --deadline "$DEADLINE" > "$SCRATCH/reminder.md"
   gh issue comment "$N" --repo meta-pytorch/torch-release-notes --body-file "$SCRATCH/reminder.md"
   ```
5. Report what changed and which areas are still in `todo/`. Ask before each
   GitHub write.

## Finalize (`--finalize`)

Finalizing never waits for a person. Whatever is on `main` is published as it
stands: worksheets still in `todo/` ship as drafted, open REVIEW comments are
dropped, and an unreplaced Highlights proposal ships without its banner.

1. Refresh first.
2. If nobody has asked yet, write an issue comment for the owner that requests
   the final review of Highlights, BC-breaking changes, deprecations and new
   features (the runbook's release-manager review) and tags the reviewer. It is
   a request; don't wait for it.
3. Generate the release body and check it:
   `python merge.py -d "$VERSION/todo" -d "$VERSION/done" -o "$VERSION/final.md" --publish`
   then `python3 scripts/check_notes.py "$VERSION" --final`. A failure here is
   mechanical (over GitHub's limits, a malformed worksheet), never a missing
   review. Fix it in the worksheets with the owner, as in Phase 7.
4. Report what was published without a review: the areas still in `todo/`,
   the REVIEW comments dropped, and whether Highlights are the AI proposal.
5. Tell the owner to paste `final.md` into a draft GitHub release, check the
   rendering, publish it at the button-press meeting, and close the review
   issue.

## Key files

| File | Role |
|---|---|
| `scripts/prefetch_commit_data.py` | batched `gh` fetch that fills commitlist.py's cache |
| `scripts/worksheet_parts.py` | split big worksheets for parallel drafting and merge them back |
| `scripts/audit_release.py` | public API allowlist and BC-linter audit, naming each PR's author (scratch report) |
| `scripts/suggest_owners.py` | owner suggestions per area from label owners, approvers and CODEOWNERS |
| `scripts/review_issue.py` | review issue body and reminder comment |
| `scripts/check_notes.py` | reconciliation and publishability checks |
| `scripts/check_release_branch_coverage.py` | release-branch coverage audit |
| `merge.py` | worksheets (+ `highlights.md`) -> `final.md` |
