# F8. Secrets in the repo and the supply chain

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

**F8. Secrets in the repo and the supply chain.** Attackers steal tokens, not passwords: the April 2026 npm attack on four SAP packages took GitHub, npm and cloud tokens from developer machines and CI. Check: `git log -p | grep -E "sk_live_|AKIA|BEGIN PRIVATE KEY"` or run gitleaks; `.env*` in `.gitignore`; `npm audit`; lockfile committed. A key that reached a public repo is burned: rotate it.
