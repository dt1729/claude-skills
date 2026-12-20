---
name: wbs-gate
description: The web-build-secure mandatory pre-launch gate - 28 items across secrets, data, access, code exposure, input and transport, payments, operations and AI features - each closed only with evidence or a waiver in the user's own words. Loaded by the web-build-secure router in its GATE state, and whenever the user asks "is it ready?", "can we launch?", "is it production-ready?" or "safe to ship?".
user-invocable: false
---

# Mandatory pre-launch gate

**Rule.** Do not say "ready to launch", "production-ready", "safe to ship", or equivalent until every item below is `[x]` with evidence (command output, file path, or screenshot) or the user has waived it explicitly. Record each waiver as `WAIVED #n — "<user's words>"`. If any item is open, report "Not ready: N open items" and list them. A passing build, a green UI, or the model's own belief is not evidence.

The 28 items (the 27 original items, plus item 28 for AI features, new in v2) are in [references/gate-items.md](references/gate-items.md). `gate.py init` copies them into `security/GATE.md`, so you only read the reference to check what an item means.

## Procedure

Scripts are in `${CLAUDE_PLUGIN_ROOT}/scripts/`. Run them with Bash, and do not read their source.

1. `python ".../gate.py" init --root .` once. It writes `security/GATE.md` and `security/evidence/`.
2. Collect evidence. Scripts cover part of the gate; the rest is manual:

   | Items | Evidence from |
   |---|---|
   | 1, 2, 24 (lockfile part) | `scan_secrets.py --out security/evidence/f1-f8-secrets.txt` |
   | 5 | `rls_check.sql` output + logged-out curl → `security/evidence/f2-rls.txt` |
   | 14 | `rate_probe.py --confirm --out security/evidence/f3-rate-<endpoint>.txt`, one per endpoint |
   | 11, 15, 16, 20, 21 | `probe_live.py --base <staging> --out security/evidence/live-probe.txt`, plus the MDN Observatory for 21 |
   | 10, 13 | Two-account IDOR test (`wbs-flaws` F4) → `security/evidence/f4-idor.txt` |
   | 22, 23 | Webhook handler path + forged success URL result (`wbs-flaws` F7) |
   | 28 | Injection tests and tool review per `wbs-flaws` F12 → `security/evidence/f12-ai.txt` |
   | 3, 4, 6–9, 12, 17–19, 24 (`npm audit`), 25–27 | Manual: state what you looked at, then a path or the command output |

   A script's PASS closes only the part it checks. Read the matching `wbs-flaws` reference for the manual part.
3. Close an item on its line: `— evidence: security/evidence/<file>`, or `— evidence: <short command output>`. A waiver is `— WAIVED #n — "<user's exact words>"`. Only the user can waive. Never write a waiver the user did not say in chat.
4. `python ".../gate.py" check --root .` and quote its first line verbatim:
   - `Not ready: N open`: list the items it prints. The router goes back to STAGE.
   - `Ready: 28/28 closed (k waived)`: also run `merge_findings.py blockers --root .`. Only when both pass may anyone say "ready".
5. When the rulebase exists (`security/RULEBASE.md`), its own §6 gate also applies, and so does `rulebase_check.py --root .`. Where the rulebase and this gate disagree, the stricter one applies.
