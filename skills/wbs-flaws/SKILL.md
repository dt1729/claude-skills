---
name: wbs-flaws
description: The web-build-secure flaw catalogue, F1-F12, for AI-built web apps. Each flaw has a check to run, a fix, and where possible a script. Loaded by the web-build-secure router and preloaded into its recon, auditor, prober, verifier and fixer agents. Use for a question about one of these flaws (frontend secrets, Supabase RLS, rate limits, IDOR, admin panels, AI-built auth, payment webhooks, repo secrets and supply chain, agent production access, source maps, HTTP headers, AI endpoints and prompt injection).
user-invocable: false
---

# Flaw catalogue (F1–F12)

One line per flaw. The full text, with the exact commands, fixes and examples, is in the reference file. **Read the reference before you run, judge or fix that flaw.** Do not apply a flaw from this index alone.

Scripts are in `${CLAUDE_PLUGIN_ROOT}/scripts/`. Run them with Bash, and do not read their source.

| F | Flaw | Reference | Script, or how to check |
|---|---|---|---|
| F1 | Secrets in the frontend bundle (`VITE_*`, `NEXT_PUBLIC_*`) | [F01](references/F01-secrets-in-the-frontend-bundle.md) | `scan_secrets.py` (build first) |
| F2 | Supabase tables without Row Level Security | [F02](references/F02-supabase-tables-without-rls.md) | `rls_check.sql`, then a logged-out curl |
| F3 | No rate limiting | [F03](references/F03-no-rate-limiting.md) | `rate_probe.py --confirm` |
| F4 | Insecure direct object references | [F04](references/F04-insecure-direct-object-references.md) | Manual: two test accounts (see the reference) |
| F5 | Discoverable admin panel | [F05](references/F05-discoverable-admin-panel.md) | `probe_live.py --admin ...` + bundle search |
| F6 | Weak AI-built auth | [F06](references/F06-weak-ai-built-auth.md) | Code review against the reference's list |
| F7 | Frontend "success" treated as proof | [F07](references/F07-frontend-success-treated-as-proof.md) | Forge the success URL; read the webhook handler |
| F8 | Secrets in the repo and the supply chain | [F08](references/F08-secrets-in-the-repo-and-the-supply-chain.md) | `scan_secrets.py`; `npm audit` |
| F9 | Agent with production access | [F09](references/F09-agent-with-production-access.md) | Inspect the agent's env; test a restore |
| F10 | Source code readable in browser DevTools | [F10](references/F10-source-code-readable-in-browser-devtools.md) | `probe_live.py` (maps, /.git, /.env) + Network tab |
| F11 | Missing HTTP security baseline | [F11](references/F11-missing-http-security-baseline.md) | `probe_live.py`; `npx @mdn/mdn-http-observatory <host>` |
| F12 | AI endpoints: prompt injection, unsafe output, excessive agency *(new in v2)* | [F12](references/F12-ai-endpoints-and-prompt-injection.md) | Manual: direct and indirect injection, tool permissions, output escaping |

Read [references/numbers.md](references/numbers.md) only when the user asks why AI-generated code needs review, or wants a figure for it.

## How to use the catalogue

- **While building:** for each file you write, ask which F-rows it touches and apply that reference's Fix. Example: a new env var means F1, a new table means F2, a new route means F4 and F5, and a route that calls an LLM means F12.
- **While auditing:** a finding names its F-number in `rule`, cites file and line, and says who the attacker is and what they get (schema: `web-build-secure` `references/handoff-schemas.md`).
- **While probing:** save every script's output to `security/evidence/` with `--out`. A probe that prints UNCHECKED is not a pass.
- A script's PASS covers only what the script checks. Each reference lists manual checks too. Both are needed before the matching gate item closes.
