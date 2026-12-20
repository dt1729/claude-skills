#!/usr/bin/env python3
"""F3: send N rapid requests to one endpoint and expect HTTP 429.

    rate_probe.py --url https://staging.example.com/api/login --confirm
                  [--method POST] [--json '{"email":"probe@example.invalid","password":"x"}']
                  [--count 30] [--out FILE]

This sends real traffic. Use it only on a host the USER named in chat, never
on production, and never against an endpoint that sends SMS or email or spends
money per call unless the user said so. --confirm is required.
Exit 0 if a 429 was seen, 1 if not.
"""
from __future__ import annotations

import argparse
import collections
import sys
import urllib.error
import urllib.request
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--method", default="POST")
    ap.add_argument("--json", default="{}")
    ap.add_argument("--count", type=int, default=30)
    ap.add_argument("--confirm", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if not a.confirm:
        print("refused: add --confirm after the user approved this host and endpoint")
        return 2
    codes: collections.Counter = collections.Counter()
    first_429 = None
    for i in range(1, a.count + 1):
        data = a.json.encode() if a.method.upper() != "GET" else None
        req = urllib.request.Request(a.url, data=data, method=a.method.upper(),
                                     headers={"Content-Type": "application/json",
                                              "User-Agent": "web-build-secure-probe/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                codes[r.status] += 1
        except urllib.error.HTTPError as e:
            codes[e.code] += 1
            if e.code == 429 and first_429 is None:
                first_429 = i
        except urllib.error.URLError as e:
            codes[f"error:{e.reason}"] += 1
    verdict = "PASS" if first_429 else "FAIL"
    line = (f"rate_probe {verdict}: {a.method.upper()} {a.url} x{a.count} -> "
            + ", ".join(f"{k}:{v}" for k, v in sorted(codes.items(), key=str))
            + (f"; first 429 at request {first_429}" if first_429 else "; no 429 seen"))
    print(line)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(line + "\n", encoding="utf-8")
    return 0 if first_429 else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
