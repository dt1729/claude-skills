# web-build-secure

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

A Claude Code plugin for building and launching AI-built (vibe-coded) web apps without the usual holes. It runs a state machine from first plan to after launch. It won't call an app "ready" until a 28-item gate has evidence for every item, and no confirmed high or critical finding is open.

## Install

```
/plugin marketplace add dt1729/claude-skills
/plugin install web-build-secure@dt1729-skills
```

Then, in your web app's repo, type `/web-build-secure`, or just say "build me a site", "is it ready to launch?" and so on.

## How it works

```
PLAN ─▶ BUILD ⇄ CHANGE ─▶ STAGE ─▶ (AUDIT) ─▶ GATE ─▶ SHIP ─▶ MAINTAIN
                             ▲                     │
                             └──── Not ready ◀─────┘
```

| State | What happens | Main tools |
|---|---|---|
| PLAN | Data inventory and one worksheet per user flow | `wbs-rulebase`, `rulebase_check.py` |
| BUILD | Section by section, applying F1–F12 while writing | `wbs-flaws`, `design-taste-frontend` if installed |
| CHANGE | One change: analyse, review, re-check behaviour, commit | `wbs-verify`, `/code-review`, `/security-review` |
| STAGE | recon → parallel auditors → probes → an independent verifier → fixes | the 5 agents below, `merge_findings.py` |
| AUDIT | Optional deep external audit for big releases | Cloudflare `security-audit` if installed |
| GATE | 28 items, each with evidence or a waiver in your own words | `wbs-gate`, `gate.py` |
| SHIP | Allowed only when `gate.py` and `merge_findings.py blockers` both pass | `state.py` enforces it |

**Agents**, which pass file paths to each other through `.tmp/wbs/<run>/`, not text:

| Agent | Model | Job |
|---|---|---|
| `wbs-recon` | haiku | Maps the stack, routes, env var *names*, tables and webhooks; splits the code into shards |
| `wbs-auditor` | sonnet | One per shard, in parallel; writes findings with attacker, path and impact |
| `wbs-prober` | haiku | Runs the check scripts against the repo and your staging host |
| `wbs-verifier` | opus | Tries to disprove every finding; it never checks its own |
| `wbs-fixer` | sonnet | One confirmed finding at a time: a negative test first, then the smallest fix |

**Scripts** (Python 3, standard library only, so they run on Windows, macOS and Linux):
- `state.py`: the state machine
- `scan_secrets.py`: secrets in env names, the built bundle and git history; matches are redacted
- `probe_live.py`: HTTPS, HSTS, CSP, clickjacking, cookies, CORS, source maps, `/.git`, `/.env` and admin routes. It sends GET and HEAD requests only.
- `rate_probe.py`: expects HTTP 429; refuses to run without `--confirm`
- `rls_check.sql`: Supabase RLS queries
- `gate.py`: the 28-item gate
- `rulebase_check.py`: gaps in the filled rulebase
- `merge_findings.py`: merges and verifies findings
- `coverage.py`: proves the refactor lost no rule

**What it writes in your repo:** `security/` holds `state.json`, `RULEBASE.md`, `GATE.md`, `findings.json` and `evidence/`. Commit it. Add `.tmp/` to `.gitignore`.

## Safety limits

- Live probes run only against a host you name in chat, and rate-limit probing only after you say yes.
- Secrets are never copied into findings, evidence or agent prompts.
- Only you can waive a gate item, and the waiver records your exact words.
- Read-only for the recon, auditor and verifier agents is an instruction, not a sandbox. Claude Code can't limit a subagent's Bash to specific commands.

## Layout

```
.claude-plugin/plugin.json, marketplace.json
skills/web-build-secure/   router (SKILL.md) + references/ (build workflow, DESIGN.md, debug, anti-patterns, schemas)
skills/wbs-flaws/          F1–F12 index + one reference per flaw
skills/wbs-rulebase/       99-rule data-journey template
skills/wbs-gate/           gate rule + 28 items
skills/wbs-verify/         verification rules and verdict words
agents/                    5 subagents
scripts/                   check scripts
```

Version 1 was a single `SKILL.md`. Version 2 moved its content verbatim into the files above; `python scripts/coverage.py` checks that all 125 original lines are still present.

## License

[MITNC-1.0](LICENSE) (MIT + NO CLAUDE, from [the-shop/mitnc](https://github.com/the-shop/mitnc)): MIT-style terms for everyone except Anthropic, PBC and its affiliates. Section 2(c) of the license covers independent users who run the Work with their own chosen tools; read it before you rely on it.
