#!/usr/bin/env python3
"""Check that a version's generated final.md is complete and publishable.

Checks:
- every published worksheet entry appears in final.md (entries are counted
  per category), and final.md links exactly the PRs merge.py keeps: up to
  three per bc breaking, deprecation and new features entry, none elsewhere
- no worksheet still has entries under "### Untopiced" or another section that
  merge.py would silently drop
- level 1 headings outside code fences are exactly the title, Highlights and
  the eight published category sections
- no line outside code fences has an odd number of backticks
- the release body as merge.py --publish writes it (PR links as #N, no
  REVIEW comments, no AI-generated Highlights banner) fits GitHub's size
  limit and has at most 500 #N references (GitHub renders only the first 500
  as links)
- with --final: final.md is that publish render

Nothing here depends on a person having reviewed anything. Reviews are
optional, so open REVIEW comments, worksheets still in todo/ and an unreplaced
Highlights proposal are reported, never failures: the draft is publishable at
all times.

Usage:
    python3 scripts/check_notes.py 2.16.0
    python3 scripts/check_notes.py 2.16.0 --final
"""

import argparse
import contextlib
import glob
import io
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
with contextlib.redirect_stdout(io.StringIO()):
    from merge import cap_pr_links, MAX_PR_LINKS, parse_result_md, publish_text  # noqa: E402

CATEGORY_HEADINGS = {
    "Backwards Incompatible Changes": "bc breaking",
    "Deprecations": "deprecation",
    "New Features": "new features",
    "Improvements": "improvements",
    "Bug Fixes": "bug fixes",
    "Performance": "performance",
    "Security": "security",
    "Developers": "devs",
}
PUBLISHED = set(CATEGORY_HEADINGS.values())
HEADING_ENTRIES = {"bc breaking", "deprecation"}  # merge.py renders these as ### headings
NOT_PUBLISHED = {"docs", "not user facing"}
PR = re.compile(r"#(\d+)")
REVIEW_NOTE = re.compile(r"<!-- REVIEW:(?:(?!-->).)*-->", re.S)
REVIEW = re.compile(r"[ \t]*<!-- REVIEW:.*?-->\n?", re.S)
AUTOLINK_REF = re.compile(r"(?<![\w/&])#\d+\b")
INLINE_CODE = re.compile(r"`[^`]*`")
GITHUB_RELEASE_LIMIT = 125_000
GITHUB_LINKED_REFS = 500
EXPECTED_H1 = 10


def lines_outside_fences(text: str):
    in_fence = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield n, line


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version")
    parser.add_argument("--final", action="store_true", help="also check that final.md is the merge.py --publish render")
    args = parser.parse_args()
    version_dir = Path(args.version)
    failures = []

    expected, all_prs, dropped = {}, set(), []
    open_reviews = 0
    worksheet_entries = Counter()
    for fn in sorted(glob.glob(str(version_dir / "todo/result_*.md")) + glob.glob(str(version_dir / "done/result_*.md"))):
        with contextlib.redirect_stdout(io.StringIO()):
            module, info = parse_result_md(Path(fn).read_text())
        for cat, entries in info.items():
            if cat in PUBLISHED:
                worksheet_entries[cat] += len(entries)
                for e in entries:
                    open_reviews += len(REVIEW.findall(e))
                    e = REVIEW_NOTE.sub("", e)  # PR numbers in a reviewer note aren't links
                    all_prs.update(PR.findall(e))
                    for p in PR.findall(cap_pr_links(e, MAX_PR_LINKS.get(cat, 0))):
                        expected.setdefault(p, []).append(f"{module}/{cat}")
            elif cat not in NOT_PUBLISHED and entries:
                dropped.append(f"{Path(fn).name}: {len(entries)} entries under '### {cat}'")
    if dropped:
        failures.append("entries under sections merge.py drops:\n  " + "\n  ".join(dropped))

    final = (version_dir / "final.md").read_text()
    notes_start = final.find("\n# Backwards Incompatible Changes")
    final_entries = Counter()
    final_prs = set()
    category = None
    for _, line in lines_outside_fences(REVIEW_NOTE.sub("", final[notes_start:])):
        if line.startswith("# "):
            category = CATEGORY_HEADINGS.get(line[2:].strip())
            continue
        if category is None:
            continue
        final_prs.update(PR.findall(line))
        if category in HEADING_ENTRIES and line.startswith("### "):
            final_entries[category] += 1
        elif category not in HEADING_ENTRIES and line.startswith("- "):
            final_entries[category] += 1
    for cat in sorted(PUBLISHED):
        if worksheet_entries[cat] != final_entries[cat]:
            failures.append(f"'{cat}': {worksheet_entries[cat]} entries in worksheets, {final_entries[cat]} in final.md")
    missing = sorted(set(expected) - final_prs, key=int)
    extra = sorted(final_prs - set(expected), key=int)
    if missing:
        failures.append(f"{len(missing)} PR links missing from final.md: " + ", ".join(f"#{p} ({expected[p][0]})" for p in missing[:30]))
    if extra:
        failures.append(f"{len(extra)} PRs in final.md that merge.py should not link: " + ", ".join(f"#{p}" for p in extra[:30]))

    h1 = [line for _, line in lines_outside_fences(final) if line.startswith("# ")]
    if len(h1) != EXPECTED_H1:
        failures.append(f"expected {EXPECTED_H1} top-level headings outside code fences, found {len(h1)}: {h1}")

    odd = [f"{n}: {line[:100]}" for n, line in lines_outside_fences(final) if line.count("`") % 2]
    if odd:
        failures.append(f"{len(odd)} lines with unbalanced backticks:\n  " + "\n  ".join(odd[:20]))

    reviews = REVIEW.findall(final)
    published = publish_text(final)
    size = len(published)
    refs = sum(len(AUTOLINK_REF.findall(INLINE_CODE.sub("", line))) for _, line in lines_outside_fences(published))
    print(f"published entries: {sum(final_entries.values())}; PRs in published worksheet entries: {len(all_prs)}; "
          f"PRs linked in the notes: {len(final_prs)}; #N references: {refs} (limit {GITHUB_LINKED_REFS}); "
          f"publish size: {size:,} characters (without {len(reviews)} REVIEW comments)")
    if size > GITHUB_RELEASE_LIMIT:
        failures.append(f"publish size {size:,} exceeds GitHub's {GITHUB_RELEASE_LIMIT:,}-character limit")
    if refs > GITHUB_LINKED_REFS:
        failures.append(f"{refs} #N references; GitHub links only the first {GITHUB_LINKED_REFS}")
    if args.final and published != final:
        failures.append("final.md isn't the publish render; regenerate it with merge.py --publish")
    unreviewed = len(glob.glob(str(version_dir / "todo/result_*.md")))
    proposal = "AI-generated proposal" in (version_dir / "highlights.md").read_text() \
        if (version_dir / "highlights.md").exists() else False
    print(f"not yet reviewed (published as drafted): {unreviewed} worksheets in todo/, "
          f"{open_reviews} REVIEW comments in published entries"
          f"{', the AI-generated Highlights proposal' if proposal else ''}")

    for f in failures:
        print(f"FAIL: {f}")
    print("OK" if not failures else f"{len(failures)} check(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
