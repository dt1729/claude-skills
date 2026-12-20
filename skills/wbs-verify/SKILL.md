---
name: wbs-verify
description: Web-build-secure verification rules - frontend success is not proof, "done" is a claim, re-check behaviour after AI rewrites, every security fix gets a negative test, never round untested up to works. Loaded by the web-build-secure router after each change, and preloaded into its verifier and fixer agents.
user-invocable: false
---

# Verification rules

- **Frontend success is not proof.** Confirm the state change at the source of truth: database row, provider dashboard, webhook log (F7).
- **"Done" is a claim, not a fact.** Agents report features complete when they are not. Run it. Show the output. A feature without an executed check is "implemented, unverified".
- **After an AI rewrite or refactor, behavior must be re-checked**: run the existing tests; if none exist, capture current behavior (requests and responses, screenshots) before the change and diff after.
- **Security fixes get a negative test**: prove the attack now fails (the logged-out curl, the cross-account request).
- State what was verified and what was not. Never round "untested" up to "works".

## Applying the rules in the workflow

- **Before a change:** if there are no tests, capture the behaviour you are about to change into `.tmp/wbs/<run>/before/` (requests and responses, screenshots). Diff the same capture after.
- **Negative test:** reproduce the attack first and save the output, then fix, then run the same attack again and save the second output. Both files go in `security/evidence/`. Record it with `merge_findings.py status --id <ID> --set fixed --commit <sha> --test <path>`. The script refuses `fixed` with no test.
- **Verdict words** (used by `wbs-verifier`; schema in the router's `references/handoff-schemas.md`):
  - `confirmed`: you reproduced it, or traced a concrete path from attacker input to impact.
  - `conditional`: it holds only if a stated deployment fact is true. Write it in `holds_if`.
  - `unclear`: you could not decide. Say what would decide it.
  - `refuted`: something in the code or config stops it. Cite where.
  - `hardening`: another control already prevents the attack, and this is a missing extra layer.
- **Report in two lists:** what was verified (with evidence paths) and what was not (with the reason). Never merge the two.
