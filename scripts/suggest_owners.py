#!/usr/bin/env python3
"""Suggest review owners for each release-notes worksheet.

Only PRs in an area's published entries count; "docs" and "not user facing"
PRs don't. A person is tied to a PR in any of three ways:

- label owner: OWNERSHIP.yaml, the source CODEOWNERS is generated from, maps
  one of the PR's labels to them. Labels say what a PR is about, so they find
  the right people even when the work lands in files someone else owns, as
  ROCm fixes do in shared CUDA sources.
- approver: they approved the PR.
- file owner: CODEOWNERS (GitHub's last-match-wins rule) gives them one of the
  files the PR changed.

People are ranked by how many of the area's PRs they are tied to, each PR
counted once per person, then by label, approval and file-owner counts, then
by handle, so the output is the same on every run. Each area gets at most
--top owners (default 3).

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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from worksheet_parts import split_worksheet  # noqa: E402

PR_LINK = re.compile(r"github\.com/pytorch/pytorch/pull/(\d+)")
PR_SHORT = re.compile(r"(?<![\w/])#(\d{4,7})\b")
PUBLISHED = {"bc breaking", "deprecation", "new features", "improvements", "bug fixes", "performance", "security", "devs"}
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


@dataclass
class LabelGroup:
    labels: frozenset[str]
    owners: tuple[str, ...]


def flow_list(text: str) -> list[str]:
    return [item.strip().strip('"').strip("'") for item in text.split(",") if item.strip()]


def parse_ownership(path: Path) -> list[LabelGroup]:
    """Label groups with owners from OWNERSHIP.yaml.

    The file's label and owner lists are YAML flow sequences on one line, so a
    line parser is enough and PyYAML isn't needed.
    """
    groups, labels, in_ownership = [], None, False
    for line in path.read_text().splitlines():
        if not line.startswith(" "):
            in_ownership = line.startswith("ownership:")
            continue
        if not in_ownership:
            continue
        m = re.match(r"\s+(?:- )?(labels|owners): \[(.*)\]\s*$", line)
        if m and m.group(1) == "labels":
            labels = frozenset(flow_list(m.group(2)))
        elif m and labels:
            owners = tuple(h.lstrip("@") for h in flow_list(m.group(2)))
            if owners:
                groups.append(LabelGroup(labels, owners))
            labels = None
    return groups


def load_labels(cache: Path, commits: dict[str, dict]) -> dict[str, set[str]]:
    """PR number -> labels, from commitlist.py's cache keyed by commit hash."""
    data = json.loads(cache.read_text())
    return {pr: set((data.get(row["commit_hash"]) or {}).get("labels") or []) for pr, row in commits.items()}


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


def worksheet_prs(path: Path, published_only: bool = True) -> list[str]:
    """PRs in the worksheet's published entries, or all of its PRs if it has none."""
    _, _, sections = split_worksheet(path.read_text())
    text = "\n".join(e for name, entries in sections.items() if name in PUBLISHED for e in entries)
    if not published_only or not text.strip():
        text = path.read_text()
    prs = PR_LINK.findall(text) + PR_SHORT.findall(text)
    return list(dict.fromkeys(prs))


def suggest(
    version_dir: Path,
    rules: list[Rule],
    commits: dict[str, dict],
    top: int,
    labels: dict[str, set[str]] | None = None,
    groups: list[LabelGroup] | None = None,
) -> list[dict]:
    labels, groups = labels or {}, groups or []
    results = []
    worksheets = sorted(version_dir.glob("todo/result_*.md")) + sorted(version_dir.glob("done/result_*.md"))
    for ws in worksheets:
        area = ws.stem.removeprefix("result_")
        prs = [pr for pr in worksheet_prs(ws) if pr in commits]
        counts = {"label": Counter(), "approver": Counter(), "CODEOWNERS": Counter()}
        ties = Counter()
        covered = 0
        for pr in prs:
            row = commits[pr]
            pr_labels = labels.get(pr, set())
            label_owners = {h for g in groups if g.labels <= pr_labels for h in g.owners} - BOT_HANDLES
            approvers = {a for a in (row.get(f"accepter_{i}") for i in (1, 2, 3)) if a and a != "None"} - BOT_HANDLES
            file_owners = {h for f in (row.get("files_changed") or "").split() for h in owners_for(f, rules)} - BOT_HANDLES
            covered += bool(file_owners)
            counts["label"].update(label_owners)
            counts["approver"].update(approvers)
            counts["CODEOWNERS"].update(file_owners)
            ties.update(label_owners | approvers | file_owners)

        order = sorted(
            ties,
            key=lambda h: (-ties[h], -counts["label"][h], -counts["approver"][h], -counts["CODEOWNERS"][h], h.lower()),
        )
        picked = [
            {"handle": h, "prs": ties[h], "sources": [src for src in counts if counts[src][h]]} for h in order[:top]
        ]
        results.append(
            {
                "area": area,
                "status": ws.parent.name,
                "worksheet": str(ws.relative_to(version_dir.parent)),
                "prs": len(prs),
                "prs_with_codeowners": covered,
                "owners": picked,
            }
        )
    return results


def to_markdown(results: list[dict]) -> str:
    lines = [
        "| Area | Status | PRs | CODEOWNERS coverage | Suggested owners |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        owners = ", ".join(f"@{o['handle']} ({o['prs']}: {'+'.join(o['sources'])})" for o in r["owners"]) or "**no owner found**"
        lines.append(f"| `{r['area']}` | {r['status']} | {r['prs']} | {r['prs_with_codeowners']}/{r['prs']} | {owners} |")
    return "\n".join(lines) + "\n"


def label_inputs(pytorch_repo: Path, cache: Path | None, commits: dict[str, dict]):
    """PR labels and OWNERSHIP.yaml label groups; empty, with a warning, if either is missing."""
    cache = cache or pytorch_repo / "scripts/release_notes/results/data.json"
    ownership = pytorch_repo / "OWNERSHIP.yaml"
    if not cache.exists() or not ownership.exists():
        print(f"warning: no label owners ({cache if not cache.exists() else ownership} not found)", file=sys.stderr)
        return {}, []
    return load_labels(cache, commits), parse_ownership(ownership)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version", help="release version directory in this repo, e.g. 2.16.0")
    parser.add_argument("--pytorch-repo", required=True, type=Path, help="pytorch/pytorch checkout with CODEOWNERS")
    parser.add_argument("--commitlist", type=Path, help="default: <version>/commitlist.csv")
    parser.add_argument("--cache", type=Path, help="commitlist.py's PR cache with labels; "
                        "default: <pytorch-repo>/scripts/release_notes/results/data.json")
    parser.add_argument("--top", type=int, default=3)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    version_dir = Path(args.version)
    rules = parse_codeowners(args.pytorch_repo / "CODEOWNERS")
    commits = load_commitlist(args.commitlist or version_dir / "commitlist.csv")
    labels, groups = label_inputs(args.pytorch_repo, args.cache, commits)
    results = suggest(version_dir, rules, commits, args.top, labels, groups)
    print(json.dumps(results, indent=2) if args.json else to_markdown(results), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
