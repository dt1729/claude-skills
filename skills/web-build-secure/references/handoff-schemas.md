# Handoff schemas

Every handoff is a file under `.tmp/wbs/<run-id>/`. An agent receives the run directory's path and writes only its own output file. `merge_findings.py` validates `shard-*.json` and `verdicts.json`, and lists every error. It never drops a record silently.

## brief.json (router → recon)

```json
{
  "root": ".",
  "staging_url": "https://staging.example.com",
  "flows": ["sign up", "log in", "checkout"],
  "out_of_scope": ["marketing pages"],
  "notes": "user said: Supabase + Stripe, Next.js app router",
  "rate_probe_ok": false,
  "test_accounts": ["security/.test-accounts/a.json", "security/.test-accounts/b.json"]
}
```

`staging_url` is exactly what the user typed in chat. `flows` comes from `security/RULEBASE.md` §2 when it exists. `rate_probe_ok` is true only after the user said yes in chat. `test_accounts` is optional: paths to test-only credentials the user created for staging. Keep that folder in `.gitignore`, and never write the files' contents into another file.

## recon.json (recon → router, auditors, prober)

```json
{
  "stack": {"framework": "next@15", "db": "supabase", "auth": "supabase-auth", "payments": "stripe", "host": "vercel"},
  "build_dirs": [".next/static"],
  "env_names": ["NEXT_PUBLIC_SUPABASE_URL", "STRIPE_SECRET_KEY"],
  "routes": [{"path": "/api/orders/[id]", "file": "app/api/orders/[id]/route.ts", "methods": ["GET"], "auth": "unknown"}],
  "admin_paths": ["/admin", "/api/admin/users"],
  "tables": ["orders", "profiles"],
  "webhooks": [{"path": "/api/stripe/webhook", "file": "app/api/stripe/webhook/route.ts"}],
  "ai_endpoints": [],
  "costly_endpoints": ["/api/login", "/api/reset"],
  "shards": [
    {"id": "auth", "files": ["app/(auth)/**", "lib/auth.ts"], "flaws": ["F4", "F5", "F6"], "rule_stages": ["S4", "S5"]},
    {"id": "data", "files": ["supabase/migrations/**", "app/api/**"], "flaws": ["F2", "F4"], "rule_stages": ["S6", "S8", "S9"]}
  ],
  "unknowns": ["no build output: F1 bundle scan needs `npm run build` first"]
}
```

`env_names` holds **names only, never values**. Keep shards to about 12 files each. Every F1–F11 must appear in at least one shard's `flaws`, or in `unknowns` with the reason.

## shard-<id>.json (auditor → merge)

A JSON array. One object per finding:

```json
{
  "id": "auth-001",
  "found_by": "wbs-auditor:auth",
  "rule": "F4",
  "file": "app/api/orders/[id]/route.ts",
  "line": 12,
  "claim": "GET returns any order by id without comparing order.user_id to the session user",
  "attacker": "any logged-in user",
  "path": "GET /api/orders/<other user's id> with own session cookie",
  "impact": "reads other users' orders: names, addresses, totals",
  "severity": "high",
  "fix": "load the order with .eq('user_id', session.user.id); return 404 on miss",
  "evidence": ["app/api/orders/[id]/route.ts:8-15"]
}
```

`severity` is one of `critical`, `high`, `medium`, `low`, `info`. Return `[]` when there are no findings: an empty array is a result, a missing file is a failure.

## probes.json (prober → verifier, router)

```json
[
  {"script": "probe_live.py", "args": "--base https://staging.example.com", "exit": 1, "out": "security/evidence/live-probe.txt", "summary": "3 FAIL, 1 UNCHECKED"},
  {"script": "rate_probe.py", "args": "--url .../api/login", "exit": 0, "out": "security/evidence/f3-rate-login.txt", "summary": "first 429 at 11"}
]
```

## verdicts.json (verifier → apply)

```json
[
  {"id": "auth-001", "verdict": "confirmed", "checked_by": "wbs-verifier",
   "evidence": ["security/evidence/f4-idor.txt"], "note": "user B's order returned 200 to user A"},
  {"id": "data-003", "verdict": "conditional", "checked_by": "wbs-verifier",
   "holds_if": "the table is exposed through the Data API", "evidence": ["supabase/migrations/0003.sql:4"]}
]
```

`verdict` is one of `confirmed`, `conditional`, `unclear`, `refuted`, `hardening`. Every finding needs exactly one verdict, and `checked_by` must differ from the finding's `found_by`.

## security/findings.json (durable, written only by merge_findings.py)

This is the finding plus its verdict, plus `status` (`open`, `fixed` or `waived`), `fixed_by` (commit), `negative_test` (path) and `note`. Change it with `merge_findings.py status`. Do not edit it by hand.
