#!/usr/bin/env python3
"""The web-build-secure state machine.

The router skill never decides the next phase from memory. It runs this
script, which reads `security/state.json` in the web app's repo and prints
the current state and the states it may move to.

    state.py status                      current state + allowed next states
    state.py init                        create security/state.json at PLAN
    state.py advance STATE --reason "…"  move, if the transition is allowed

Moving to SHIP is guarded: it runs gate.py and merge_findings.py --blockers
and refuses unless both pass. Exit codes: 0 ok, 1 refused, 2 usage error.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

STATES = ("PLAN", "BUILD", "CHANGE", "STAGE", "AUDIT", "GATE", "SHIP", "MAINTAIN")

# What each state means, printed with `status` so the router can quote it.
MEANING = {
    "PLAN": "Fill security/RULEBASE.md: data inventory and one worksheet per flow.",
    "BUILD": "Build section by section; apply F1-F12 while writing.",
    "CHANGE": "One change: review it, re-check behaviour, commit.",
    "STAGE": "Deployed to staging: recon, audit, probe, verify, fix.",
    "AUDIT": "Big release: a full external audit is running or merged.",
    "GATE": "Run the 27-item gate against staging evidence.",
    "SHIP": "Gate closed and no open confirmed high/critical finding.",
    "MAINTAIN": "Live. Re-run the gate when a flow, host or header changes.",
}

ALLOWED = {
    "PLAN": ("BUILD",),
    "BUILD": ("CHANGE", "STAGE", "PLAN"),
    "CHANGE": ("BUILD", "CHANGE", "STAGE", "PLAN"),
    "STAGE": ("AUDIT", "GATE", "CHANGE"),
    "AUDIT": ("GATE", "STAGE"),
    "GATE": ("SHIP", "STAGE"),
    "SHIP": ("MAINTAIN",),
    "MAINTAIN": ("CHANGE", "STAGE", "PLAN"),
}


def _path(root: Path) -> Path:
    return root / "security" / "state.json"


def _load(root: Path) -> dict:
    p = _path(root)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def _save(root: Path, data: dict) -> None:
    p = _path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def _ship_guard(root: Path) -> list[str]:
    """Reasons SHIP is refused; empty means allowed."""
    reasons = []
    gate = subprocess.run(
        [sys.executable, str(HERE / "gate.py"), "check", "--root", str(root)],
        capture_output=True, text=True,
    )
    if gate.returncode != 0:
        reasons.append("gate: " + (gate.stdout.strip().splitlines() or ["failed"])[0])
    blockers = subprocess.run(
        [sys.executable, str(HERE / "merge_findings.py"), "blockers", "--root", str(root)],
        capture_output=True, text=True,
    )
    if blockers.returncode != 0:
        reasons.append("findings: " + (blockers.stdout.strip().splitlines() or ["failed"])[0])
    return reasons


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("status", "init", "advance"))
    ap.add_argument("state", nargs="?")
    ap.add_argument("--reason", default="")
    ap.add_argument("--root", default=".", help="the web app's repo root")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    data = _load(root)

    if a.cmd == "init":
        if data:
            print(f"already initialised at {data['state']}; nothing changed")
            return 0
        data = {"state": "PLAN", "history": [{"to": "PLAN", "at": _now(), "reason": "init"}]}
        _save(root, data)
        print("state: PLAN\n" + MEANING["PLAN"])
        return 0

    if not data:
        print("no security/state.json; run: state.py init")
        return 1

    cur = data["state"]
    if a.cmd == "status":
        print(f"state: {cur}\n{MEANING[cur]}")
        print("next: " + ", ".join(ALLOWED[cur]))
        return 0

    target = (a.state or "").upper()
    if target not in STATES:
        print(f"unknown state {a.state!r}; one of {', '.join(STATES)}")
        return 2
    if target not in ALLOWED[cur]:
        print(f"refused: {cur} -> {target} is not allowed; next: {', '.join(ALLOWED[cur])}")
        return 1
    if target == "SHIP":
        reasons = _ship_guard(root)
        if reasons:
            print("refused: SHIP is blocked")
            for r in reasons:
                print("  " + r)
            return 1
    if not a.reason:
        print("refused: --reason is required, it is the audit trail")
        return 2
    data["state"] = target
    data["history"].append({"from": cur, "to": target, "at": _now(), "reason": a.reason})
    _save(root, data)
    print(f"state: {target}\n{MEANING[target]}\nnext: {', '.join(ALLOWED[target])}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
