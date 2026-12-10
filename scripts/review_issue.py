#!/usr/bin/env python3
"""Write the body of a release's review issue, or a reminder comment for it.

The review issue in meta-pytorch/torch-release-notes is where a release's
notes are reviewed. It lists every area that has published entries, with its
worksheet, open REVIEW comments, BC-breaking and deprecation entries and
suggested owners (tagged), plus the audit items. The table is a snapshot from
when the issue opens; nobody keeps it up to date. Every request, question and
reminder goes on the issue, so nobody has to be messaged individually.

Usage:
    # body for a new issue, which is opened with the release-notes-review label
    python3 scripts/review_issue.py 2.16.0 --pytorch-repo ../pytorch \\
        --deadline "Friday, December 11" --audit-items audit-items.md > body.md
    gh issue create --repo meta-pytorch/torch-release-notes --label release-notes-review \\
        --title "[2.16.0] Release notes review" --body-file body.md

    # a comment that tags the owners of areas still in todo/
    python3 scripts/review_issue.py 2.16.0 --pytorch-repo ../pytorch \\
        --reminder --deadline "Friday, December 11" > comment.md

The audit-items file holds Markdown checklist lines written after the audits,
for example:
    - [ ] @someone: pytorch/pytorch#123 adds `foo` to the public API allowlist ...
Refer to pytorch PRs as `pytorch/pytorch#N`: in this repository's issues a bare
`#N` links to this repository.
"""

import argparse
import contextlib
import io
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
with contextlib.redirect_stdout(io.StringIO()):
    from merge import parse_result_md  # noqa: E402
from suggest_owners import label_inputs, load_commitlist, parse_codeowners, suggest  # noqa: E402

REPO = "https://github.com/meta-pytorch/torch-release-notes"
TEMPLATE = ROOT / ".claude/skills/draft-release-notes/templates/review-issue.md"
PUBLISHED = {"bc breaking", "deprecation", "new features", "improvements", "bug fixes", "performance", "security", "devs"}


def areas(version_dir: Path, pytorch_repo: Path, cache: Path | None = None) -> list[dict]:
    """Areas with at least one published entry, with location, counts and owners."""
    rules = parse_codeowners(pytorch_repo / "CODEOWNERS")
    commits = load_commitlist(version_dir / "commitlist.csv")
    labels, groups = label_inputs(pytorch_repo, cache, commits)
    suggestions = suggest(version_dir, rules, commits, 3, labels, groups)
    owners = {r["area"]: [o["handle"] for o in r["owners"]] for r in suggestions}
    out = []
    for status in ("todo", "done"):
        for path in sorted((version_dir / status).glob("result_*.md")):
            text = path.read_text()
            with contextlib.redirect_stdout(io.StringIO()):
                area, info = parse_result_md(text)
            published = sum(len(v) for k, v in info.items() if k in PUBLISHED)
            if not published:
                continue
            body = text[re.search(r"^## (?!\d+\.)", text, re.M).start():]
            out.append({
                "area": area,
                "status": status,
                "path": f"{version_dir.name}/{status}/{path.name}",
                "review_comments": body.count("<!-- REVIEW:"),
                "bc_entries": len(info.get("bc breaking", [])) + len(info.get("deprecation", [])),
                "owners": owners.get(path.stem.removeprefix("result_"), []),
            })
    return sorted(out, key=lambda a: a["area"].lower())


def link(path: str) -> str:
    return f"{REPO}/blob/main/{quote(path)}"


def areas_table(rows: list[dict]) -> str:
    lines = [
        "| Area | REVIEW comments | BC-breaking and deprecation entries | Suggested owners |",
        "|---|---|---|---|",
    ]
    for a in rows:
        owners = " ".join(f"@{h}" for h in a["owners"]) or "none found; volunteers welcome"
        lines.append(f"| [`{a['area']}`]({link(a['path'])}) | {a['review_comments']} | {a['bc_entries']} | {owners} |")
    return "\n".join(lines)


def new_body(version: str, rows: list[dict], deadline: str, audit_items: str, template: Path) -> str:
    text = template.read_text()
    replacements = {
        "<version>": version,
        "<tree>": f"{REPO}/tree/main/{version}",
        "<miscategorized>": link(f"{version}/miscategorized.md"),
        "<final>": link(f"{version}/final.md"),
        "<deadline>": deadline,
        "<areas>": areas_table(rows),
        "<audit items>": audit_items.strip() or "None.",
    }
    for key, value in replacements.items():
        text = text.replace(key, value)
    return text


def reminder(rows: list[dict], deadline: str) -> str:
    pending = [a for a in rows if a["status"] == "todo"]
    if not pending:
        return "Every area has been reviewed. Thank you!\n"
    lines = [f"Reminder: the review closes on **{deadline}**. These areas are still in `todo/` "
             "and will ship as drafted unless someone reviews them:", ""]
    for a in pending:
        owners = " ".join(f"@{h}" for h in a["owners"]) or "no suggested owner"
        lines.append(f"- [`{a['area']}`]({link(a['path'])}): {owners}")
    lines += ["", "If you can't review yours, say so here so someone else can take it."]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version", help="release version directory in this repo, e.g. 2.16.0")
    parser.add_argument("--pytorch-repo", required=True, type=Path, help="pytorch/pytorch checkout with CODEOWNERS")
    parser.add_argument("--deadline", default="<deadline>", help='review deadline, e.g. "Friday, December 11"')
    parser.add_argument("--audit-items", type=Path, help="Markdown checklist of audit items for the new issue")
    parser.add_argument("--cache", type=Path, help="commitlist.py's PR cache with labels (see suggest_owners.py)")
    parser.add_argument("--template", type=Path, default=TEMPLATE)
    parser.add_argument("--reminder", action="store_true", help="write a comment tagging owners of unreviewed areas")
    args = parser.parse_args()

    version_dir = Path(args.version)
    rows = areas(version_dir, args.pytorch_repo, args.cache)
    if args.reminder:
        print(reminder(rows, args.deadline), end="")
    else:
        items = args.audit_items.read_text() if args.audit_items else ""
        print(new_body(version_dir.name, rows, args.deadline, items, args.template), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
