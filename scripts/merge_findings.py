#!/usr/bin/env python3
"""Merge, verify-join and count findings. Schemas: skills/web-build-secure/references/handoff-schemas.md

    merge_findings.py merge    --run .tmp/wbs/<run>   shard-*.json -> findings.json
    merge_findings.py apply    --run .tmp/wbs/<run>   findings + verdicts.json -> security/findings.json
    merge_findings.py import   --file X.json --root . external findings (e.g. Cloudflare audit) -> security/findings.json
    merge_findings.py status   --id ID --set fixed|waived|open [--commit SHA] [--test PATH] [--note "..."]
    merge_findings.py blockers --root .               exit 1 while a confirmed high/critical is open

Every command prints a one-line summary first. Exit 2 on schema errors,
with every error listed: a shard is never silently dropped.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SEVERITIES = ("critical", "high", "medium", "low", "info")
VERDICTS = ("confirmed", "unclear", "conditional", "refuted", "hardening")
STATUSES = ("open", "fixed", "waived")
FINDING_KEYS = ("id", "found_by", "rule", "file", "claim", "attacker", "path", "impact", "severity", "fix")
VERDICT_KEYS = ("id", "verdict", "evidence", "checked_by")


def _read(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def _write(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _validate_finding(f: dict, where: str) -> list[str]:
    errs = [f"{where}: missing {k}" for k in FINDING_KEYS if not f.get(k)]
    if f.get("severity") not in SEVERITIES:
        errs.append(f"{where}: severity {f.get('severity')!r} not in {SEVERITIES}")
    return errs


def cmd_merge(run: Path) -> int:
    shards = sorted(run.glob("shard-*.json"))
    if not shards:
        print(f"no shard-*.json in {run}")
        return 2
    out, errs, seen = [], [], {}
    for s in shards:
        try:
            items = _read(s)
        except json.JSONDecodeError as e:
            errs.append(f"{s.name}: not JSON ({e})")
            continue
        for i, f in enumerate(items):
            errs += _validate_finding(f, f"{s.name}[{i}]")
            key = (f.get("rule"), f.get("file"), f.get("line"))
            if key in seen:
                seen[key].setdefault("also_reported_by", []).append(s.name)
                continue
            f["shard"] = s.name
            seen[key] = f
            out.append(f)
    if errs:
        print(f"schema errors: {len(errs)}")
        for e in errs:
            print("  " + e)
        return 2
    _write(run / "findings.json", out)
    print(f"merged {len(out)} findings from {len(shards)} shards -> {run / 'findings.json'}")
    return 0


def _durable(root: Path) -> Path:
    return root / "security" / "findings.json"


def _load_durable(root: Path) -> list[dict]:
    p = _durable(root)
    return _read(p) if p.exists() else []


def cmd_apply(run: Path, root: Path) -> int:
    findings = {f["id"]: f for f in _read(run / "findings.json")}
    verdicts = _read(run / "verdicts.json")
    errs = []
    for i, v in enumerate(verdicts):
        errs += [f"verdicts[{i}]: missing {k}" for k in VERDICT_KEYS if not v.get(k)]
        if v.get("verdict") not in VERDICTS:
            errs.append(f"verdicts[{i}]: verdict {v.get('verdict')!r} not in {VERDICTS}")
        if v.get("id") not in findings:
            errs.append(f"verdicts[{i}]: no finding with id {v.get('id')!r}")
        elif v.get("checked_by") == findings[v["id"]].get("found_by"):
            errs.append(f"verdicts[{i}]: checked by its own finder ({v['checked_by']})")
    unchecked = set(findings) - {v.get("id") for v in verdicts}
    errs += [f"finding {u}: no verdict" for u in sorted(unchecked)]
    if errs:
        print(f"schema errors: {len(errs)}")
        for e in errs:
            print("  " + e)
        return 2
    durable = {f["id"]: f for f in _load_durable(root)}
    for v in verdicts:
        rec = {**findings[v["id"]], **{k: v[k] for k in v if k != "id"}}
        rec["status"] = durable.get(v["id"], {}).get("status", "open")
        durable[v["id"]] = rec
    _write(_durable(root), list(durable.values()))
    print(f"applied {len(verdicts)} verdicts -> {_durable(root)}")
    return 0


def cmd_import(file: Path, root: Path) -> int:
    raw = _read(file)
    items = raw.get("findings", raw) if isinstance(raw, dict) else raw
    durable = {f["id"]: f for f in _load_durable(root)}
    n = 0
    for i, f in enumerate(items):
        sev = str(f.get("severity", "")).lower()
        if sev not in SEVERITIES:
            print(f"skipped [{i}]: severity {f.get('severity')!r} unknown")
            continue
        fid = f"ext-{f.get('id', i)}"
        verdict = str(f.get("verdict", f.get("second_check", "unclear"))).lower()
        durable[fid] = {
            "id": fid, "source": str(file), "rule": f.get("class", f.get("rule", "external")),
            "file": f.get("file", f.get("location", "")), "claim": f.get("title", f.get("claim", "")),
            "severity": sev, "verdict": verdict if verdict in VERDICTS else "unclear",
            "status": durable.get(fid, {}).get("status", "open"), "raw": f,
        }
        n += 1
    _write(_durable(root), list(durable.values()))
    print(f"imported {n} external findings -> {_durable(root)}")
    return 0


def cmd_status(root: Path, fid: str, status: str, commit: str, test: str, note: str) -> int:
    durable = _load_durable(root)
    for f in durable:
        if f["id"] == fid:
            if status == "fixed" and not test:
                print("refused: a fix needs --test, the negative test that proves the attack now fails")
                return 1
            if status == "waived" and not note:
                print("refused: a waiver needs --note with the user's own words")
                return 1
            f.update({"status": status, "fixed_by": commit or f.get("fixed_by"),
                      "negative_test": test or f.get("negative_test"), "note": note or f.get("note")})
            _write(_durable(root), durable)
            print(f"{fid}: {status}")
            return 0
    print(f"no finding {fid}")
    return 1


def cmd_blockers(root: Path) -> int:
    open_ = [f for f in _load_durable(root)
             if f.get("status") == "open" and f.get("verdict") in ("confirmed", "conditional")
             and f.get("severity") in ("critical", "high")]
    if open_:
        print(f"blocked: {len(open_)} open confirmed high/critical")
        for f in open_:
            print(f"  {f['id']} [{f['severity']}] {f.get('rule')} {f.get('file')}: {f.get('claim', '')[:80]}")
        return 1
    print("no open confirmed high/critical findings")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("merge", "apply", "import", "status", "blockers"))
    ap.add_argument("--run")
    ap.add_argument("--root", default=".")
    ap.add_argument("--file")
    ap.add_argument("--id")
    ap.add_argument("--set", choices=STATUSES)
    ap.add_argument("--commit", default="")
    ap.add_argument("--test", default="")
    ap.add_argument("--note", default="")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    if a.cmd == "merge":
        return cmd_merge(Path(a.run))
    if a.cmd == "apply":
        return cmd_apply(Path(a.run), root)
    if a.cmd == "import":
        return cmd_import(Path(a.file), root)
    if a.cmd == "status":
        return cmd_status(root, a.id, a.set, a.commit, a.test, a.note)
    return cmd_blockers(root)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
