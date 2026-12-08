#!/usr/bin/env python3
"""Split big release-notes worksheets for parallel drafting, then merge them back.

    python3 scripts/worksheet_parts.py split 2.16.0/todo/result_inductor.md 3
        -> 2.16.0/.parts/inductor-1.md ... inductor-3.md (each a mini worksheet)
    python3 scripts/worksheet_parts.py merge 2.16.0/todo/result_inductor.md
        -> rewrites the worksheet's sections from its drafted parts, keeping its preamble
"""

import glob
import os
import re
import sys

SECTIONS = ["bc breaking", "deprecation", "new features", "improvements", "bug fixes",
            "performance", "docs", "devs", "Untopiced", "not user facing", "security"]
FINAL_SECTIONS = [s for s in SECTIONS if s != "Untopiced"]


def split_worksheet(text):
    """Return (preamble, area, {section: [entry, ...]}); an entry keeps its continuation lines."""
    m = re.search(r"^## (?!\d+\.)(.+)$", text, re.M)
    preamble, area, body = text[: m.start()], m.group(1).strip(), text[m.end():]
    entries, current = {}, None
    for line in body.split("\n"):
        h = re.match(r"^### (.+?)\s*$", line)
        if h:
            current = h.group(1)
            entries.setdefault(current, [])
            continue
        if current is None:
            continue
        items = entries[current]
        if line.startswith("- ") or (line.strip() and not line.startswith((" ", "<!--")) and not items):
            items.append(line)
        elif items:
            items[-1] += "\n" + line
    return preamble, area, {s: [e.rstrip() for e in es if e.strip()] for s, es in entries.items()}


def render(area, entries, sections):
    out = [f"## {area}"]
    for sec in sections + [s for s in entries if s not in sections and entries[s]]:
        out.append(f"### {sec}")
        out.extend(entries.get(sec, []))
    return "\n".join(out) + "\n"


def parts_dir(worksheet):
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(worksheet))), ".parts")


def cmd_split(worksheet, n):
    _, area, entries = split_worksheet(open(worksheet).read())
    flat = [(sec, e) for sec in SECTIONS for e in entries.get(sec, [])]
    os.makedirs(parts_dir(worksheet), exist_ok=True)
    size = -(-len(flat) // n)
    for k in range(n):
        part = {}
        for sec, e in flat[k * size:(k + 1) * size]:
            part.setdefault(sec, []).append(e)
        out = os.path.join(parts_dir(worksheet), f"{area}-{k + 1}.md")
        open(out, "w").write(render(area, part, SECTIONS))
        print(out, sum(len(v) for v in part.values()))


def cmd_merge(worksheet):
    preamble, area, _ = split_worksheet(open(worksheet).read())
    merged = {}
    for part in sorted(glob.glob(os.path.join(parts_dir(worksheet), f"{glob.escape(area)}-*.md"))):
        for sec, es in split_worksheet(open(part).read())[2].items():
            merged.setdefault(sec, []).extend(es)
    leftover = merged.pop("Untopiced", [])
    if leftover:
        print(f"WARNING: {len(leftover)} entries still under Untopiced in {area}'s parts", file=sys.stderr)
        merged["Untopiced"] = leftover
    open(worksheet, "w").write(preamble.rstrip() + "\n\n" + render(area, merged, FINAL_SECTIONS))
    print(worksheet, {s: len(v) for s, v in merged.items() if v})


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "split":
        cmd_split(sys.argv[2], int(sys.argv[3]))
    elif len(sys.argv) == 3 and sys.argv[1] == "merge":
        cmd_merge(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)
