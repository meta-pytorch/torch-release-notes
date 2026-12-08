#!/usr/bin/env python3
"""Prefill pytorch/pytorch's release-notes commit cache with batched GitHub queries.

scripts/release_notes/commitlist.py --create_new fetches one PR per GraphQL
call, which takes 30-40 minutes for a release. This script computes the same
commit range, reads commit data from git locally, fetches PR labels, authors
and approvers 50 PRs per query through `gh api graphql`, and writes them to
the results/data.json cache that commitlist.py reads. commitlist.py then
finishes in seconds and produces the same commitlist.csv.

Needs only the Python standard library and an authenticated `gh`.

Usage:
    python3 scripts/prefetch_commit_data.py --pytorch-repo ../pytorch v2.15.0 origin/orig/release/2.16
"""

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

PR_RESOLVED = re.compile(r"Pull Request resolved: https://github.com/pytorch/pytorch/pull/([0-9]+)")
BATCH = 50
PR_FIELDS = """
      number
      author { login }
      reviews(last: 5, states: APPROVED) { nodes { author { login } } }
      labels(first: 30) { nodes { name } }
"""


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


def read_commits(repo: Path, base: str, endpoint: str) -> dict[str, dict]:
    merge_base = git(repo, "merge-base", base, endpoint).strip()
    # commitlist.py keys its cache by the abbreviated hash `git log --oneline`
    # prints, so use the same abbreviation (%h). --no-renames matches the
    # `git diff-tree --name-only` that commitlist.py runs per commit.
    out = git(repo, "log", "--reverse", "--format=%x1e%h%x1f%s%x1f%b%x1f", "--name-only", "--no-renames",
              f"{merge_base}..{endpoint}")
    commits = {}
    for record in out.split("\x1e")[1:]:
        sha, title, body, files = record.split("\x1f")
        body = body.strip()
        matches = PR_RESOLVED.findall(body)
        commits[sha] = {
            "title": title.strip(),
            "body": body,
            "pr_number": matches[0] if matches else None,
            "files_changed": [f for f in files.strip().split("\n") if f],
            "labels": [],
            "author": "",
            "accepters": [],
        }
    return commits


def graphql(query: str) -> dict:
    for attempt in range(5):
        proc = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"], capture_output=True, text=True)
        if proc.returncode == 0 or proc.stdout.strip().startswith("{"):
            return json.loads(proc.stdout)
        print(f"gh api graphql failed (attempt {attempt + 1}): {proc.stderr.strip()[:300]}", file=sys.stderr)
        time.sleep(2**attempt * 5)
    raise RuntimeError("gh api graphql kept failing; check `gh auth status`")


def fetch_prs(numbers: list[str]) -> dict[str, dict]:
    results = {}
    for start in range(0, len(numbers), BATCH):
        chunk = numbers[start : start + BATCH]
        aliases = "\n".join(f"pr{n}: pullRequest(number: {n}) {{ {PR_FIELDS} }}" for n in chunk)
        data = graphql(f'{{ repository(owner: "pytorch", name: "pytorch") {{ {aliases} }} }}')
        repo = (data.get("data") or {}).get("repository") or {}
        for n in chunk:
            if repo.get(f"pr{n}") is not None:
                results[n] = repo[f"pr{n}"]
        print(f"fetched {min(start + BATCH, len(numbers))}/{len(numbers)} PRs", file=sys.stderr)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("base", help="last stable release tag, e.g. v2.15.0")
    parser.add_argument("endpoint", help="last commit of the new release, e.g. origin/orig/release/2.16")
    parser.add_argument("--pytorch-repo", required=True, type=Path)
    parser.add_argument("--cache", type=Path, help="default: <pytorch-repo>/scripts/release_notes/results/data.json")
    args = parser.parse_args()

    cache_path = args.cache or args.pytorch_repo / "scripts/release_notes/results/data.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}

    commits = {sha: c for sha, c in read_commits(args.pytorch_repo, args.base, args.endpoint).items() if sha not in cache}
    numbers = sorted({c["pr_number"] for c in commits.values() if c["pr_number"]}, key=int)
    prs = fetch_prs(numbers)
    missing = []
    for sha, c in commits.items():
        pr = prs.get(c["pr_number"]) if c["pr_number"] else None
        if c["pr_number"] and pr is None:
            missing.append(c["pr_number"])
            c["author"] = "None"
        elif pr is not None:
            c["labels"] = [label["name"] for label in pr["labels"]["nodes"]]
            c["author"] = (pr["author"] or {}).get("login", "ghost")
            c["accepters"] = sorted({r["author"]["login"] for r in pr["reviews"]["nodes"] if r["author"]})
        cache[sha] = c

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache))
    print(f"cached {len(commits)} new commits ({len(numbers)} PRs) in {cache_path}", file=sys.stderr)
    if missing:
        print(f"{len(missing)} PRs not found on GitHub: {', '.join(missing[:20])}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
