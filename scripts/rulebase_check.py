#!/usr/bin/env python3
"""Check a filled security/RULEBASE.md for gaps.

    rulebase_check.py [--root .]

Reports, per section:
  placeholder  a `<…>` or `<word>` template placeholder still present
  no-evidence  a worksheet row marked pass with an empty Evidence cell
  bad-status   a worksheet Status not in open / pass / n/a / waived
  bad-waiver   a WAIVED line not in the template's §6 format
  blocker-open a worksheet row still open whose rules include a severity-B rule
Exit 0 when no placeholder, no-evidence, bad-status or bad-waiver remains.
Open rows are listed but do not fail the check: the gate decides launch.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"<(?:…|\.\.\.|[a-zA-Z][^<>\n|`]{0,40})>")
WAIVER_OK = re.compile(r"WAIVED [A-Z]{2,3}-\d+ on .+ — .+, .+, .+, .+")
STATUSES = {"open", "pass", "n/a", "waived"}
RULE_ROW = re.compile(r"^\| ([A-Z]{2,3})-(\d+) \|.*\| ([BHM]) \| [^|]* \| [^|]* \|\s*$")
RANGE = re.compile(r"([A-Z]{2,3})-(\d+)(?:…|\.\.\.)(\d+)")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    p = Path(a.root).resolve() / "security" / "RULEBASE.md"
    if not p.exists():
        print(f"rulebase_check: {p} missing; copy the template there first")
        return 1
    lines = p.read_text(encoding="utf-8").splitlines()

    blockers = {(m.group(1), int(m.group(2))) for l in lines if (m := RULE_ROW.match(l)) and m.group(3) == "B"}
    problems: list[str] = []
    opens: list[str] = []
    section = "?"
    in_worksheet = False
    for n, line in enumerate(lines, 1):
        if line.startswith("## "):
            section = line[3:].strip()
            in_worksheet = False
        if line.startswith("| Stage |"):
            in_worksheet = True
            continue
        if line.startswith("**Flow:**") or line.startswith("**Value lifetime"):
            in_worksheet = line.startswith("**Flow:**")
        if section == "?" or section.startswith(("4.", "How to use", "6.")):
            pass  # rule tables and instructions legitimately mention <…> in prose
        else:
            for m in PLACEHOLDER.finditer(line):
                problems.append(f"placeholder  {n}: [{section}] {m.group(0)}")
        if "WAIVED" in line and not line.lstrip().startswith("- An **H** rule") and not WAIVER_OK.search(line):
            problems.append(f"bad-waiver   {n}: {line.strip()[:100]}")
        if in_worksheet and line.startswith("| S") or (in_worksheet and line.startswith("| X1")):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 6 or set(cells[1:]) <= {"", "—"}:
                continue
            stage, rules, evidence, status = cells[0], cells[3], cells[4], cells[5].lower()
            if status and status not in STATUSES:
                problems.append(f"bad-status   {n}: {stage}: {status!r}")
            if status == "pass" and (not evidence or PLACEHOLDER.search(evidence)):
                problems.append(f"no-evidence  {n}: {stage} marked pass")
            if status in ("", "open"):
                hit = [f"{m.group(1)}-{i}" for m in RANGE.finditer(rules)
                       for i in range(int(m.group(2)), int(m.group(3)) + 1) if (m.group(1), i) in blockers]
                opens.append(f"{'blocker-open' if hit else 'open        '} {n}: {stage}" + (f" (B: {', '.join(hit[:6])})" if hit else ""))

    print(f"rulebase_check: {len(problems)} problems, {len(opens)} open worksheet rows")
    for x in problems + opens:
        print("  " + x)
    return 1 if problems else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
