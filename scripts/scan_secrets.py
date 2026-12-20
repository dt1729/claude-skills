#!/usr/bin/env python3
"""F1 + F8: secrets in env names, in the built client bundle, and in git history.

    scan_secrets.py [--root .] [--build dist .next/static build out] [--out FILE]

Runs the same checks as SKILL.md F1/F8 (wbs-flaws/references/F01, F08),
without needing grep. Matches are REDACTED in the output (first 4 chars and
length), so the evidence file can be committed. Exit 0 clean, 1 hits.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

PUBLIC_SECRET_NAME = re.compile(r"(VITE_|NEXT_PUBLIC_)\w*(SECRET|PRIVATE|SERVICE|TOKEN|PASSWORD)")
KEY = re.compile(
    r"sk_live_[A-Za-z0-9]+|sb_secret_[A-Za-z0-9_-]+|service_role|AKIA[0-9A-Z]{16}"
    r"|sk-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
SOURCE_DIRS = ("src", "app", "pages", "lib", "components")
TEXT_EXT = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".json", ".map", ".css", ".txt", ".env"}


def _redact(s: str) -> str:
    return f"{s[:4]}…({len(s)} chars)"


def _files(base: Path):
    for p in base.rglob("*"):
        if p.is_file() and "node_modules" not in p.parts and (p.suffix in TEXT_EXT or p.name.startswith(".env")):
            yield p


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--build", nargs="*", default=["dist", ".next/static", "build", "out"])
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    hits: list[str] = []
    notes: list[str] = []

    # 1. Secret-looking names behind a public prefix, in env files and source.
    for base in [root, *[root / d for d in SOURCE_DIRS]]:
        if not base.exists():
            continue
        cands = base.glob(".env*") if base == root else _files(base)
        for p in cands:
            if not p.is_file():
                continue
            for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                m = PUBLIC_SECRET_NAME.search(line)
                if m:
                    hits.append(f"F1 public-prefixed secret name: {p.relative_to(root)}:{n}: {m.group(0)}")

    # 2. Key patterns in the built client output. No build output = unchecked, not clean.
    built = [root / b for b in a.build if (root / b).exists()]
    if not built:
        notes.append("F1 bundle: no build output found (" + ", ".join(a.build) + "); build first. UNCHECKED.")
    for b in built:
        for p in _files(b):
            for m in KEY.finditer(p.read_text(encoding="utf-8", errors="replace")):
                hits.append(f"F1 key in bundle: {p.relative_to(root)}: {_redact(m.group(0))}")

    # 3. .env ignored.
    gi = root / ".gitignore"
    if not gi.exists() or not re.search(r"^\s*\.env", gi.read_text(encoding="utf-8"), re.M):
        hits.append("F8 .env* is not in .gitignore")

    # 4. Git history.
    try:
        log = subprocess.run(["git", "-C", str(root), "log", "-p", "--all", "--no-color"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        if log.returncode != 0:
            notes.append("F8 history: not a git repo or git failed. UNCHECKED.")
        else:
            for m in KEY.finditer(log.stdout):
                hits.append(f"F8 key in git history: {_redact(m.group(0))} (rotate it; history is public once pushed)")
    except FileNotFoundError:
        notes.append("F8 history: git not installed. UNCHECKED.")

    lockfiles = ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock")
    if (root / "package.json").exists() and not any((root / f).exists() for f in lockfiles):
        hits.append("F8 no lockfile committed")

    summary = f"scan_secrets: {len(hits)} hits, {len(notes)} unchecked"
    body = "\n".join([summary, *("  HIT  " + h for h in hits), *("  NOTE " + n for n in notes)])
    print(body)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(body + "\n", encoding="utf-8")
    return 1 if hits else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
