---
name: draft-release-notes
description: Produce the complete first draft of the release notes for a PyTorch minor release (X.Y.0) in one run - commit list, every area worksheet drafted, cherry-picks, API and BC audits, suggested owners, a proposed Highlights section, final.md and the announcement text - so devs only have to review and fix it through PRs. Also refreshes a draft after dev PRs and new cherry-picks, and prepares the publish-ready GitHub release body. Use when the release-notes owner says "draft the 2.16 release notes", "/draft-release-notes 2.16.0", "refresh the release notes draft", or "finalize the release notes".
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
- `--refresh`: fold in merged dev PRs and new cherry-picks, re-run the checks (see "Refresh")
- `--finalize`: produce the publish-ready release body (see "Finalize")

## How the process works

1. The release-notes owner runs this skill. It opens one draft PR in this repo
   with `<version>/` fully drafted.
2. The owner announces the draft, using the text this skill writes, and tags
   the suggested owners.
3. Devs review their area's worksheet in `<version>/todo/`, fix it, resolve every
   `<!-- REVIEW: ... -->` marker, move the file to `<version>/done/`, and open a
   PR. `todo/` means "drafted, not yet reviewed by an owner"; `done/` means
   "owner reviewed". `final.md` is always generated from both, so the notes are
   complete even for areas nobody reviews.
4. The owner runs `--refresh` as PRs land, then `--finalize` before release day.

The per-area worksheets are the source of truth. Never hand-edit `final.md`:
put every fix in a worksheet (or `highlights.md`) and regenerate.

There is one `final.md`, and it is the release body: the same entries, with
the same capped PR links, as what gets published. During review merge.py
writes the links as `[#N](url)`, because GitHub doesn't turn `#N` into a link
in repository files. `--finalize` regenerates it with `--short-links`, which
writes them as `#N`; that is the text pasted into the GitHub release.

## Ground rules

- Read and follow these skills; this one only adds what they lack:
  `gen-commitlist`, `gen-release-notes` (entry format, categories, verification
  rules), `categorize-miscategorized`, `process-cherry-picks`, `gen-final-notes`
  (verification and copy-edit rules). Where this skill differs, this skill wins.
- Public GitHub writes need the user's explicit OK for that exact action:
  pushing a branch, opening or editing a PR, commenting. Open PRs as drafts.
  Never post announcements or message people; write the text for the owner.
- Mark AI-written prose that a human has not reviewed: the PR description says
  the draft is AI-generated, and `highlights.md` starts with the AI-generated
  banner (Phase 6).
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
> - Drop PRs reverted and not relanded before the branch cut, and their reverts.
> - When an entry groups several PRs, list all of them, most representative
>   first (the published notes keep at most the first three, and only for
>   bc breaking, deprecation and new features).
> - Where you are not sure (placement, user impact, a claim you could not
>   verify, a BC example you could not run), keep your best draft and add an
>   HTML comment on the line after the entry:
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
original PR on main, found through the `cherry picked from commit` trailer),
remove entries for changes reverted on the branch, and log every release-branch
commit and where it went in `<version>/cherrypicks.md`. Release-only, CI, pin
and test changes go under "not user facing" in the log only. Commit.

## Phase 5: Audits

```bash
python3 scripts/audit_release.py "$VERSION" --pytorch-repo "$PYTORCH" \
    --base "$BASE" --release "origin/release/X.Y" -o "$VERSION/AUDIT.md"
python3 scripts/check_release_branch_coverage.py "$VERSION" --pytorch-repo "$PYTORCH" >> "$VERSION/AUDIT.md"
```

Read `AUDIT.md`. For each BC-linter suppression flagged as missing from
`bc breaking`, read the PR diff and either write the BC entry in its worksheet
(with a REVIEW marker) or add a line under the table saying why it is not
BC-breaking. For each allowlist addition, say in one line whether it looks
legitimate; the owner chases authors. Fix any coverage gap the coverage script
reports. Commit.

## Phase 6: Highlights proposal

Write `<version>/highlights.md`, which `merge.py` places under `# Highlights`.
Start it with this banner, verbatim:

```markdown
> **AI-generated proposal.** Drafted from this release's New Features entries; replace it with the release blog's highlights before publishing.
```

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
   **worksheets**, not to `final.md`. Fan out read-only reviewers per worksheet
   group; apply edits serially.
2. Generate:
   ```bash
   python merge.py -d "$VERSION/todo" -d "$VERSION/done" -o "$VERSION/final.md"
   ```
   If it fails with `no nice name for <area>`, add the area to
   `module_name_mapping` in `merge.py`.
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

## Phase 8: Review guide and announcement

```bash
python3 scripts/suggest_owners.py "$VERSION" --pytorch-repo "$PYTORCH" > /tmp/owners.md
```

Write `<version>/REVIEW.md` from [templates/REVIEW.md](templates/REVIEW.md):
the reviewer instructions, the owner table (append each area's count of
REVIEW markers and BC entries), the deadline the owner gave you, and the open
items from `AUDIT.md`.

Write the Workplace and dev-discuss posts from
[templates/announcement.md](templates/announcement.md) to a file outside the
repo and show them to the owner. Owners in the table are GitHub handles; the
owner maps Meta employees to Workplace names.

Commit.

## Phase 9: Hand off

Report to the owner:
- inputs used, commit count, PRs per section, REVIEW marker count
- `AUDIT.md` findings that need a human
- anything skipped (unrunnable BC examples, unmerged cherry-picks, LOW-confidence routing)
- the announcement drafts

Then ask before pushing `relnotes-<version>` and opening the draft PR. The PR
description lists the phases run, the numbers above, and says the content is
AI-generated and awaiting owner review.

## Refresh (`--refresh`)

Run after dev PRs merge or new cherry-picks land. Never overwrite human edits:
an entry a dev changed stays as they wrote it.

1. `git pull`; re-run Phase 4 for cherry-picks not yet in `cherrypicks.md`.
2. Re-run Phase 3 for anything devs added to `miscategorized.md`.
3. Re-run Phase 5, then Phase 7 steps 2-3, and update the status column in `REVIEW.md`.
4. Report what changed and which areas are still in `todo/`.

## Finalize (`--finalize`)

1. Refresh first.
2. Confirm `highlights.md` no longer carries the AI-generated banner (the owner
   replaced or approved it); if it does, stop and ask.
3. Generate the release body with short links and check it:
   `python merge.py -d "$VERSION/todo" -d "$VERSION/done" -o "$VERSION/final.md" --short-links`
   then `python3 scripts/check_notes.py "$VERSION"`.
4. Tell the owner to paste `final.md` into a draft GitHub release, check the
   rendering, and publish it at the button-press meeting.

## Key files

| File | Role |
|---|---|
| `scripts/prefetch_commit_data.py` | batched `gh` fetch that fills commitlist.py's cache |
| `scripts/worksheet_parts.py` | split big worksheets for parallel drafting and merge them back |
| `scripts/audit_release.py` | allowlist and BC-linter audit -> `AUDIT.md` |
| `scripts/suggest_owners.py` | CODEOWNERS-based owner suggestions per area |
| `scripts/check_notes.py` | reconciliation and publishability checks |
| `scripts/check_release_branch_coverage.py` | release-branch coverage audit |
| `merge.py` | worksheets (+ `highlights.md`) -> `final.md` |
