#!/usr/bin/env python3
"""Check that a version's generated final.md is complete and publishable.

Checks:
- every PR in a published section of a worksheet appears in final.md, and
  final.md cites no PR that no worksheet publishes
- no worksheet still has entries under "### Untopiced" or another section that
  merge.py would silently drop
- level 1 headings outside code fences are exactly the title, Highlights and
  the nine category sections
- no line outside code fences has an odd number of backticks
- the release body, with PR links shortened to #N and REVIEW comments
  removed, fits GitHub's limit
- with --final: no `<!-- REVIEW: ... -->` comments and no AI-generated
  Highlights banner remain

Usage:
    python3 scripts/check_notes.py 2.16.0
    python3 scripts/check_notes.py 2.16.0 --final
"""

import argparse
import glob
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from merge import parse_result_md  # noqa: E402

PUBLISHED = {"bc breaking", "deprecation", "new features", "improvements", "bug fixes",
             "performance", "docs", "security", "devs"}
NOT_PUBLISHED = {"not user facing"}
PR = re.compile(r"#(\d+)")
FULL_LINK = re.compile(r"\[#(\d+)\]\(https://github\.com/pytorch/pytorch/pull/\d+\)")
REVIEW = re.compile(r"[ \t]*<!-- REVIEW:.*?-->\n?", re.S)
GITHUB_RELEASE_LIMIT = 125_000
EXPECTED_H1 = 11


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
    parser.add_argument("--final", action="store_true", help="also require no REVIEW comments or AI banner")
    args = parser.parse_args()
    version_dir = Path(args.version)
    final_path = version_dir / "final.md"
    failures = []

    published, dropped = {}, []
    for fn in sorted(glob.glob(str(version_dir / "todo/result_*.md")) + glob.glob(str(version_dir / "done/result_*.md"))):
        module, info = parse_result_md(Path(fn).read_text())
        for cat, entries in info.items():
            if cat in PUBLISHED:
                for e in entries:
                    for p in PR.findall(e):
                        published.setdefault(p, []).append(f"{module}/{cat}")
            elif cat not in NOT_PUBLISHED and entries:
                dropped.append(f"{Path(fn).name}: {len(entries)} entries under '### {cat}'")
    if dropped:
        failures.append("entries under sections merge.py drops:\n  " + "\n  ".join(dropped))

    final = final_path.read_text()
    body = [line for _, line in lines_outside_fences(final) if not (line.startswith("- [") and "](#" in line)]
    final_prs = set(PR.findall("\n".join(body)))
    missing = sorted(set(published) - final_prs, key=int)
    extra = sorted(final_prs - set(published), key=int)
    if missing:
        failures.append(f"{len(missing)} PRs missing from final.md: " + ", ".join(f"#{p} ({published[p][0]})" for p in missing[:30]))
    # Highlights cite PRs in HTML comments and may mention issues; only flag
    # extras outside the Highlights block.
    highlights_end = final.find("\n# Backwards Incompatible Changes")
    extra = [p for p in extra if f"#{p}" not in final[:highlights_end]]
    if extra:
        failures.append(f"{len(extra)} PRs in final.md that no worksheet publishes: " + ", ".join(f"#{p}" for p in extra[:30]))

    h1 = [line for _, line in lines_outside_fences(final) if line.startswith("# ")]
    if len(h1) != EXPECTED_H1:
        failures.append(f"expected {EXPECTED_H1} top-level headings outside code fences, found {len(h1)}: {h1}")

    odd = [f"{n}: {line[:100]}" for n, line in lines_outside_fences(final) if line.count("`") % 2]
    if odd:
        failures.append(f"{len(odd)} lines with unbalanced backticks:\n  " + "\n  ".join(odd[:20]))

    reviews = REVIEW.findall(final)
    size = len(REVIEW.sub("", FULL_LINK.sub(r"#\1", final)))
    print(f"user-facing PRs: {len(published)}; in final.md: {len(final_prs)}; "
          f"publish size: {size:,} characters (without {len(reviews)} REVIEW comments)")
    if size > GITHUB_RELEASE_LIMIT:
        failures.append(f"publish size {size:,} exceeds GitHub's {GITHUB_RELEASE_LIMIT:,}-character limit")
    if args.final and reviews:
        failures.append(f"{len(reviews)} REVIEW comments remain")
    if args.final and "AI-generated proposal" in final:
        failures.append("the AI-generated Highlights proposal is still in place")

    for f in failures:
        print(f"FAIL: {f}")
    print("OK" if not failures else f"{len(failures)} check(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
