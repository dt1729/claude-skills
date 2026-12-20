#!/usr/bin/env python3
"""Lossless-refactor check: every line of the original SKILL.md still exists.

    coverage.py [--ref 1a02819] [--path .claude/skills/web-build-secure/SKILL.md]

Reads the original from git, splits its body into lines (bullets, numbered
items, paragraphs, table rows, code lines), normalises markdown markers and
whitespace, and looks for each one in the concatenated text of every
skills/**/*.md file. Top-level "## n. Title" headings are layout, not rules,
and are skipped. RULEBASE.template.md must match byte for byte.

Exit 0 when nothing is missing; otherwise prints every missing line, exit 1.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def norm(s: str) -> str:
    s = re.sub(r"^\s*(#+|[-*]|\d+\.|- \[[ xX]\])\s+", "", s)
    s = re.sub(r"^\s*- \[[ xX]\]\s+", "", s)
    s = s.replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", s).strip()


def git_show(ref: str, path: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:{path}"],
                          capture_output=True, text=True, encoding="utf-8", check=True).stdout


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="1a02819")
    ap.add_argument("--path", default=".claude/skills/web-build-secure/SKILL.md")
    a = ap.parse_args(argv)

    original = git_show(a.ref, a.path).split("\n---\n", 1)[1]
    haystack = "\n".join(norm(line) for p in sorted((ROOT / "skills").rglob("*.md"))
                         for line in p.read_text(encoding="utf-8").splitlines())

    missing, checked = [], 0
    for line in original.splitlines():
        if not line.strip() or re.match(r"^## \d\. ", line) or line.strip() == "```" or line.startswith("```"):
            continue
        n = norm(line)
        if not n:
            continue
        checked += 1
        if n not in haystack:
            missing.append(line.strip())

    rb_old = git_show(a.ref, a.path.replace("SKILL.md", "RULEBASE.template.md"))
    rb_new_p = ROOT / "skills" / "wbs-rulebase" / "references" / "RULEBASE.template.md"
    rb_ok = rb_new_p.exists() and rb_new_p.read_text(encoding="utf-8") == rb_old

    print(f"coverage: {checked - len(missing)}/{checked} original lines present; "
          f"RULEBASE.template.md {'identical' if rb_ok else 'CHANGED OR MISSING'}")
    for m in missing:
        print("  MISSING " + m[:140])
    return 0 if not missing and rb_ok else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
