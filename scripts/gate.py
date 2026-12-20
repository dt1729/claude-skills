#!/usr/bin/env python3
"""The pre-launch gate (every item in gate-items.md), checked mechanically.

    gate.py init  [--root .]   write security/GATE.md from the item list
    gate.py check [--root .]   exit 0 only if every item is closed

An item is closed when it is `[x]` AND carries evidence, or when it carries
a waiver in the user's own words. Formats, one item per line:

    - [ ] 5. RLS enabled on every exposed table ... (F2)
    - [x] 5. RLS enabled ... (F2) — evidence: security/evidence/f2-rls.txt
    - [x] 9. Backups exist ... (F9) — WAIVED #9 — "no backups until beta, I accept"

Evidence is a path (it must exist and be non-empty) or a short inline
description of command output. A passing build, "works", "done", "ok" or
"verified" alone is refused: SKILL.md §5 says the model's belief is not
evidence. `--` is accepted for `—`.

Output starts with one line the router quotes verbatim:
    Ready: T/T closed (N waived)          exit 0
    Not ready: N open                     exit 1
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ITEMS = HERE.parent / "skills" / "wbs-gate" / "references" / "gate-items.md"
TOTAL = len(re.findall(r"^\s*- \[ \] \d+\. ", ITEMS.read_text(encoding="utf-8"), re.M))

ITEM = re.compile(r"^\s*- \[( |x|X)\] (\d+)\. (.*)$")
EVIDENCE = re.compile(r"(?:—|--)\s*evidence:\s*(\S.*)$")
WAIVER = re.compile(r"(?:—|--)\s*WAIVED #(\d+)\s*(?:—|--)\s*\"([^\"]{3,})\"")
EMPTY_CLAIMS = {"works", "it works", "done", "ok", "verified", "passes", "build passes", "yes"}


def _template() -> str:
    lines = ITEMS.read_text(encoding="utf-8").splitlines()
    out = ["# Pre-launch gate", "",
           "Close an item with `— evidence: <path or output>` or "
           "`— WAIVED #n — \"<user's words>\"`. Run `gate.py check`.", ""]
    for line in lines:
        if line.startswith("### "):
            out += ["", line[4:]]
        elif ITEM.match(line):
            out.append(line)
    return "\n".join(out).strip() + "\n"


def check(text: str, root: Path) -> tuple[list[str], int]:
    """Return (problems, waived_count)."""
    seen: dict[int, str] = {}
    problems: list[str] = []
    waived = 0
    for line in text.splitlines():
        m = ITEM.match(line)
        if not m:
            continue
        box, num, rest = m.group(1), int(m.group(2)), m.group(3)
        if num in seen:
            problems.append(f"#{num}: listed twice")
            continue
        seen[num] = rest
        w = WAIVER.search(rest)
        if w:
            if int(w.group(1)) != num:
                problems.append(f"#{num}: waiver names #{w.group(1)}")
            else:
                waived += 1
            continue
        if box == " ":
            problems.append(f"#{num}: open — {rest[:90]}")
            continue
        e = EVIDENCE.search(rest)
        if not e:
            problems.append(f"#{num}: [x] with no evidence")
            continue
        ev = e.group(1).strip().strip("`")
        if ev.lower().rstrip(".") in EMPTY_CLAIMS:
            problems.append(f"#{num}: {ev!r} is a claim, not evidence")
            continue
        if "/" in ev and " " not in ev:
            p = (root / ev)
            if not p.exists() or p.stat().st_size == 0:
                problems.append(f"#{num}: evidence file {ev} missing or empty")
    missing = sorted(set(range(1, TOTAL + 1)) - set(seen))
    for n in missing:
        problems.append(f"#{n}: missing from GATE.md")
    return problems, waived


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="pre-launch gate")
    ap.add_argument("cmd", choices=("init", "check"))
    ap.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    gate = root / "security" / "GATE.md"

    if a.cmd == "init":
        if gate.exists():
            print(f"{gate} exists; nothing changed")
            return 0
        gate.parent.mkdir(parents=True, exist_ok=True)
        (root / "security" / "evidence").mkdir(exist_ok=True)
        gate.write_text(_template(), encoding="utf-8")
        print(f"wrote {gate}")
        return 0

    if not gate.exists():
        print(f"Not ready: {TOTAL} open (no security/GATE.md; run gate.py init)")
        return 1
    problems, waived = check(gate.read_text(encoding="utf-8"), root)
    if problems:
        print(f"Not ready: {len(problems)} open")
        for p in problems:
            print("  " + p)
        return 1
    print(f"Ready: {TOTAL}/{TOTAL} closed ({waived} waived)")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
