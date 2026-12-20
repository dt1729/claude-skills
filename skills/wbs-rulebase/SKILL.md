---
name: wbs-rulebase
description: The web-build-secure data-journey rulebase - 99 stack-neutral rules that follow data from classification through browser, wire, server memory, storage and logs to deletion, each with a check, severity, enforcement level and nearest OWASP ASVS 5.0.0 requirement - plus the flow worksheet and value-lifetime table. Loaded by the web-build-secure router in its PLAN state, and preloaded into its auditor agent. Use when the user asks for a rulebase, security rules, a threat review, or "what rules should this app follow".
user-invocable: false
---

# Data-journey rulebase

`RULEBASE.template.md` (in this skill's folder) is a stack-neutral rulebase of 99 rules organised by where data is on its journey: classify, collect, transit, entry, identity, session lifetime, processing, server memory, storage, rendering, browser memory, third parties, inbound events, logs, retention, operations, plus cross-cutting cryptographic agility. Each rule has an ID, a check, a severity, an enforcement level and the nearest OWASP ASVS 5.0.0 requirement.

- When the user asks for a rulebase, security rules, a threat review, or "what rules should this app follow": copy the template into the project as `RULEBASE.md`, fill in the data inventory from the actual code and schema, and complete one flow worksheet (including the value lifetime table) per user-visible flow.
- §4 and §5 of this skill are the fast path for a launch check; the rulebase is the full version. If they disagree, the stricter one applies.
- Never mark a rule passed without recording the evidence its check produced.

The template is at [references/RULEBASE.template.md](references/RULEBASE.template.md). In this plugin, "§4 and §5" above mean the `wbs-flaws` and `wbs-gate` skills, and the project copy goes to `security/RULEBASE.md`.

## Procedure

Scripts are in `${CLAUDE_PLUGIN_ROOT}/scripts/`. Run them with Bash, and do not read their source.

1. If `security/RULEBASE.md` does not exist, copy the template there unchanged.
2. **Data inventory (§1):** read the schema, migrations, form fields and env config. Make one row per stored or transmitted item. Every field the code stores must have a row (rule CL-1).
3. **Flows (§2):** list the user-visible flows from the routes and pages. Confirm the list with the user, because they know which flows matter.
4. **Worksheet (§5 of the template):** one copy per flow, including the value lifetime table and the six questions. Read only the rule stages that the flow touches.
5. Delete the rules that cannot apply, and write why on the same line (the template requires this).
6. `python ".../rulebase_check.py" --root .`. It lists the `<…>` placeholders still left, and every worksheet row marked `pass` with no evidence. Fix these until it exits 0, or until the only rows left are `open` with an owner.
7. Statuses in worksheet rows: `open`, `pass`, `n/a` or `waived`. `pass` needs an evidence link. `waived` needs the template's §6 format: `WAIVED <ID> on <flow> — <who>, <date>, <reason>, <review date>`.
