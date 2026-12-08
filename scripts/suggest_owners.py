#!/usr/bin/env python3
"""Suggest review owners for each release-notes worksheet.

Owners come from pytorch/pytorch's CODEOWNERS: every PR in a worksheet is
mapped to the files it changed (from the version's commitlist.csv), each file
is matched against CODEOWNERS with GitHub's last-match-wins rule, and the
handles that own the most PRs in the area are suggested. Where CODEOWNERS
covers less than half of an area's PRs, the people who approved the most of
them lead the list, followed by the top CODEOWNERS handle. Each area gets at
most --top owners (default 3), ranked by PR count, ties broken by handle, so
the output is the same on every run.

Usage:
    python3 scripts/suggest_owners.py 2.16.0 --pytorch-repo ../pytorch
    python3 scripts/suggest_owners.py 2.16.0 --pytorch-repo ../pytorch --json
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

PR_LINK = re.compile(r"github\.com/pytorch/pytorch/pull/(\d+)")
PR_SHORT = re.compile(r"(?<![\w/])#(\d{4,7})\b")
BOT_HANDLES = {"pytorchbot", "pytorchmergebot", "facebook-github-bot", "pytorch-bot", "pytorchgreenlight", "github-actions"}


@dataclass
class Rule:
    regex: re.Pattern
    owners: tuple[str, ...]


def glob_to_regex(pattern: str) -> re.Pattern:
    """Translate one CODEOWNERS pattern (gitignore syntax) into a regex."""
    anchored = pattern.startswith("/") or "/" in pattern.rstrip("/")
    body = pattern.strip("/")
    directory = pattern.endswith("/")
    out = []
    i = 0
    while i < len(body):
        if body.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif body.startswith("**", i):
            out.append(".*")
            i += 2
        elif body[i] == "*":
            out.append("[^/]*")
            i += 1
        elif body[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(body[i]))
            i += 1
    prefix = "^" if anchored else "^(?:.*/)?"
    # A pattern names a file or a directory; a directory owns everything below it.
    suffix = "/.*$" if directory else "(?:/.*)?$"
    return re.compile(prefix + "".join(out) + suffix)


def parse_codeowners(path: Path) -> list[Rule]:
    rules = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        owners = tuple(p.lstrip("@") for p in parts[1:] if p.startswith("@"))
        rules.append(Rule(glob_to_regex(parts[0]), owners))
    return rules


def owners_for(path: str, rules: list[Rule]) -> tuple[str, ...]:
    for rule in reversed(rules):
        if rule.regex.match(path):
            return rule.owners
    return ()


def load_commitlist(path: Path) -> dict[str, dict]:
    csv.field_size_limit(sys.maxsize)
    by_pr = {}
    with path.open() as f:
        for row in csv.DictReader(f):
            m = PR_LINK.search(row.get("pr_link") or "")
            if m:
                by_pr[m.group(1)] = row
    return by_pr


def worksheet_prs(path: Path) -> list[str]:
    text = path.read_text()
    prs = PR_LINK.findall(text) + PR_SHORT.findall(text)
    return list(dict.fromkeys(prs))


def ranked(counts: Counter) -> list[tuple[str, int]]:
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))


def suggest(version_dir: Path, rules: list[Rule], commits: dict[str, dict], top: int) -> list[dict]:
    results = []
    worksheets = sorted(version_dir.glob("todo/result_*.md")) + sorted(version_dir.glob("done/result_*.md"))
    for ws in worksheets:
        area = ws.stem.removeprefix("result_")
        prs = worksheet_prs(ws)
        owned = Counter()
        approvers = Counter()
        covered = 0
        for pr in prs:
            row = commits.get(pr)
            if row is None:
                continue
            handles = set()
            for f in (row.get("files_changed") or "").split():
                handles.update(owners_for(f, rules))
            handles -= BOT_HANDLES
            if handles:
                covered += 1
            owned.update(handles)
            approvers.update(
                a for a in (row.get(f"accepter_{i}") for i in (1, 2, 3)) if a and a not in BOT_HANDLES and a != "None"
            )
        # CODEOWNERS leaves many paths unowned (for example most of
        # torch/_dynamo), so when it covers under half the area's PRs, the
        # people who approved the most of them lead, followed by the top owner.
        owners = [(h, n, "CODEOWNERS") for h, n in ranked(owned)]
        if covered * 2 < len(prs) or not owners:
            lead = owners[:1]
            appr = [(h, n, "approver") for h, n in ranked(approvers) if all(h != o[0] for o in lead)]
            picked = (appr[: top - len(lead)] + lead + owners[1:])[:top]
        else:
            picked = owners[:top]
        results.append(
            {
                "area": area,
                "status": ws.parent.name,
                "worksheet": str(ws.relative_to(version_dir.parent)),
                "prs": len(prs),
                "prs_with_codeowners": covered,
                "owners": [{"handle": h, "prs": n, "source": src} for h, n, src in picked],
            }
        )
    return results


def to_markdown(results: list[dict]) -> str:
    lines = [
        "| Area | Status | PRs | CODEOWNERS coverage | Suggested owners |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        owners = ", ".join(
            f"@{o['handle']} ({o['prs']}{'' if o['source'] == 'CODEOWNERS' else ' approved'})" for o in r["owners"]
        ) or "**no owner found**"
        lines.append(f"| `{r['area']}` | {r['status']} | {r['prs']} | {r['prs_with_codeowners']}/{r['prs']} | {owners} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version", help="release version directory in this repo, e.g. 2.16.0")
    parser.add_argument("--pytorch-repo", required=True, type=Path, help="pytorch/pytorch checkout with CODEOWNERS")
    parser.add_argument("--commitlist", type=Path, help="default: <version>/commitlist.csv")
    parser.add_argument("--top", type=int, default=3)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    version_dir = Path(args.version)
    rules = parse_codeowners(args.pytorch_repo / "CODEOWNERS")
    commits = load_commitlist(args.commitlist or version_dir / "commitlist.csv")
    results = suggest(version_dir, rules, commits, args.top)
    print(json.dumps(results, indent=2) if args.json else to_markdown(results), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
