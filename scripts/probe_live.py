#!/usr/bin/env python3
"""F5, F10, F11 against a running site: read-only GET/HEAD requests only.

    probe_live.py --base https://staging.example.com [--admin /admin /dashboard ...] [--out FILE]

Run it only against a host the USER named in chat. It sends no credentials,
submits nothing and changes nothing. Each check prints PASS, FAIL or UNCHECKED
with the observed value. Exit 0 if no FAIL, 1 otherwise.

Checks:
  F11.1 http -> https redirect        F11.2 HSTS max-age >= 1 year
  F11.3 frame-ancestors or X-Frame-Options   F11.5 cookie flags (Set-Cookie on /)
  F11.6 Cross-Origin-Resource-Policy  F11.7 X-Content-Type-Options nosniff
  F11.8 Content-Security-Policy present (and no 'unsafe-inline' in script-src)
  F11.9 CORS does not reflect a foreign Origin / no * with credentials
  F11.10 Referrer-Policy              F11.12 robots.txt lists no private path
  F10  /.git/config, /.env 404/403; no public .map for page scripts
  F5   admin paths answer 401/403/404 logged out (a 200 is FAIL; 3xx is UNCHECKED: check the target)
"""
from __future__ import annotations

import argparse
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

UA = "web-build-secure-probe/1.0"
FOREIGN = "https://probe.invalid"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


_opener = urllib.request.build_opener(_NoRedirect, urllib.request.HTTPSHandler(context=ssl.create_default_context()))


def fetch(url: str, method: str = "GET", headers: dict | None = None, limit: int = 400_000):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, **(headers or {})})
    try:
        r = _opener.open(req, timeout=20)
        return r.status, r.headers, r.read(limit) if method == "GET" else b""
    except urllib.error.HTTPError as e:
        return e.code, e.headers, b""
    except (urllib.error.URLError, TimeoutError, ssl.SSLError) as e:
        return None, None, str(e).encode()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--admin", nargs="*", default=["/admin", "/dashboard", "/api/admin"])
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    base = a.base.rstrip("/")
    u = urllib.parse.urlparse(base)
    rows: list[tuple[str, str, str]] = []

    def row(check, verdict, seen):
        rows.append((verdict, check, seen))

    st, h, body = fetch(base + "/")
    if st is None:
        print(f"probe_live: cannot reach {base}: {body.decode(errors='replace')}")
        return 1
    g = lambda k: (h.get(k) or "") if h else ""

    # F11.1
    if u.scheme == "https":
        hs, hh, _ = fetch("http://" + u.netloc + "/", method="HEAD")
        loc = (hh.get("Location") if hh else "") or ""
        if hs is None:
            row("F11.1 http->https", "PASS", "plain http refused")
        elif hs in (301, 302, 307, 308) and loc.startswith("https://"):
            row("F11.1 http->https", "PASS", f"{hs} -> {loc}")
        else:
            row("F11.1 http->https", "FAIL", f"http answered {hs} Location={loc!r}")
    else:
        row("F11.1 https", "FAIL", "base URL is not https")

    hsts = g("Strict-Transport-Security")
    m = re.search(r"max-age=(\d+)", hsts)
    row("F11.2 HSTS", "PASS" if m and int(m.group(1)) >= 31536000 else "FAIL", hsts or "absent")

    csp = g("Content-Security-Policy")
    xfo = g("X-Frame-Options")
    fa = "frame-ancestors" in csp
    row("F11.3 clickjacking", "PASS" if fa or xfo.upper() in ("DENY", "SAMEORIGIN") else "FAIL",
        f"frame-ancestors={'yes' if fa else 'no'} X-Frame-Options={xfo or 'absent'}")

    cookies = h.get_all("Set-Cookie") if h else None
    if not cookies:
        row("F11.5 cookies", "UNCHECKED", "no Set-Cookie on /; check after login")
    else:
        bad = [c.split("=")[0] for c in cookies
               if not all(f in c.lower() for f in ("secure", "httponly", "samesite"))]
        row("F11.5 cookies", "FAIL" if bad else "PASS", f"missing flags on: {bad}" if bad else f"{len(cookies)} ok")

    corp = g("Cross-Origin-Resource-Policy")
    row("F11.6 CORP", "PASS" if corp else "FAIL", corp or "absent")
    nos = g("X-Content-Type-Options")
    row("F11.7 nosniff", "PASS" if nos.lower() == "nosniff" else "FAIL", nos or "absent")
    if not csp:
        ro = g("Content-Security-Policy-Report-Only")
        row("F11.8 CSP", "FAIL", "report-only: " + ro[:80] if ro else "absent")
    else:
        sp = re.search(r"script-src([^;]*)", csp)
        unsafe = sp and "'unsafe-inline'" in sp.group(1) and "nonce-" not in sp.group(1)
        row("F11.8 CSP", "FAIL" if unsafe else "PASS", csp[:120])

    cs, ch, _ = fetch(base + "/", headers={"Origin": FOREIGN})
    acao = (ch.get("Access-Control-Allow-Origin") if ch else "") or ""
    acac = ((ch.get("Access-Control-Allow-Credentials") if ch else "") or "").lower()
    if acao == FOREIGN:
        row("F11.9 CORS", "FAIL", "reflects a foreign Origin")
    elif acao == "*" and acac == "true":
        row("F11.9 CORS", "FAIL", "* with credentials")
    else:
        row("F11.9 CORS", "PASS", f"ACAO={acao or 'absent'} (also check each API origin)")

    rp = g("Referrer-Policy")
    row("F11.10 Referrer-Policy", "PASS" if rp else "FAIL", rp or "absent")

    rs, _, rb = fetch(base + "/robots.txt")
    if rs == 200:
        dis = re.findall(r"(?im)^disallow:\s*(\S+)", rb.decode(errors="replace"))
        priv = [d for d in dis if re.search(r"admin|internal|private|dashboard|staff|backup", d, re.I)]
        row("F11.12 robots.txt", "FAIL" if priv else "PASS",
            f"advertises {priv}" if priv else f"{len(dis)} disallow lines, none look private")

    for path in ("/.git/config", "/.env", "/.git/HEAD"):
        s, _, b = fetch(base + path)
        leaked = s == 200 and (b"[core]" in b or b"=" in b or b"ref:" in b)
        row(f"F10 {path}", "FAIL" if leaked else "PASS", f"HTTP {s}")

    html = body.decode(errors="replace")
    scripts = re.findall(r"<script[^>]+src=[\"']([^\"']+\.m?js)[^\"']*[\"']", html)[:15]
    if not scripts:
        row("F10 source maps", "UNCHECKED", "no <script src> on /")
    for s_ in scripts:
        url = urllib.parse.urljoin(base + "/", s_)
        ms, _, _ = fetch(url + ".map", method="HEAD")
        row(f"F10 map {s_[-50:]}", "FAIL" if ms == 200 else "PASS", f"{url}.map -> {ms}")

    for p in a.admin:
        s, hh, _ = fetch(base + p)
        if s == 200:
            row(f"F5 {p}", "FAIL", "200 logged out (a client redirect does not count)")
        elif s in (301, 302, 303, 307, 308):
            row(f"F5 {p}", "UNCHECKED", f"{s} -> {(hh.get('Location') if hh else '')}; check the API routes too")
        else:
            row(f"F5 {p}", "PASS", f"HTTP {s}")

    fails = sum(1 for r in rows if r[0] == "FAIL")
    unchecked = sum(1 for r in rows if r[0] == "UNCHECKED")
    lines = [f"probe_live {base}: {fails} FAIL, {unchecked} UNCHECKED, {len(rows)} checks"]
    lines += [f"  {v:<9} {c:<28} {s}" for v, c, s in rows]
    lines.append("  NOTE also run: npx @mdn/mdn-http-observatory " + u.netloc)
    out = "\n".join(lines)
    print(out)
    if a.out:
        from pathlib import Path
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(out + "\n", encoding="utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
