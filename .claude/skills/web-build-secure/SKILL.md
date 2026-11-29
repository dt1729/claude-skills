---
name: web-build-secure
description: Build and security-review AI-built (vibe-coded) websites and web apps. Use when vibe coding, building a site with Claude Code, Lovable or v0, reviewing an AI-built app, or before launching one. Covers the Claude Code + Framer Motion + 21st.dev build workflow with a DESIGN.md brand file, screenshot-to-build and v0 component generation; the recurring security flaws (secrets in VITE_ or NEXT_PUBLIC_ frontend bundles, Supabase Row Level Security missing, no rate limiting, IDOR, discoverable admin panels, weak AI-built auth, trusting frontend payment success instead of backend webhooks, source code and source maps exposed in browser DevTools, missing HTTP security headers); a mandatory pre-launch checklist gate; and a debug workflow (analyse before refactoring, Chrome DevTools MCP, verify behavior after AI rewrites). Includes a stack-neutral data-journey rulebase template mapped to OWASP ASVS 5.0.
---

# Web Build Secure

Direct, checklist-driven guidance for building and shipping AI-assisted web apps. Every security claim names the check to run. Run the check; do not assume.

## 1. When to use

- Building a site or web app with Claude Code, Lovable, v0, Cursor, or a one-prompt builder.
- Reviewing an AI-built app that has users, logins, payments, or a database.
- Any time the user says "launch", "ship", "go live", "deploy to production", or asks "is it ready?" → run §5.
- Debugging or refactoring AI-generated code → §6 and §7.

## 2. Build workflow

1. **Pick the lane.** One-prompt builders (Readdy, Emergent, MGX, Lovable, Accio) suit brochure sites and prototypes. Anything with accounts, payments, or user data goes through a code workflow you can review. A 60-second build is a draft, not a launch.
2. **Scaffold** Next.js + Tailwind with Claude Code. Add Framer Motion (now published as `motion`) only for motion that DESIGN.md specifies.
3. **Write DESIGN.md first** (§3) so the model stops guessing.
4. **Build section by section**, not one giant prompt. Review each diff before the next section.
5. **Screenshot-to-build**: give a reference screenshot and rebuild it. Expect roughly 70–80% accuracy; plan for the rest: responsive states, accessibility, empty and error states. Only clone designs the user has rights to.
6. **Components**: v0 or 21st.dev prompts. Read a third-party prompt and its generated code before accepting it.
7. **Third-party skills and prompt packs** (e.g. "UI UX Pro Max", template libraries): community resources that may copy scripts into the project. Read them and ask the user before installing. They are optional, not a secret ingredient.
8. **Autonomous agents** (Jules, OpenClaw, local Ollama + Claude Code): give a goal, but scope the credentials. No production database URL and no broad cloud token in an agent session; keep dev, staging and prod separate (see F9).
9. **Know the bill.** A solo app with ~20K users can run on a few hundred dollars a month across hosting, UI generation, database and domain. Set spend caps on every metered API before launch.

**Hype filter.** "A $10K website from four steps" is a workflow pattern wrapped in marketing. Use the pattern; ignore "agencies are dead". Keep the technique from sponsored demos and drop the pitch.

## 3. DESIGN.md convention

Keep `DESIGN.md` at the repo root. Read it before writing any UI. Never invent a color, font, or spacing value that is not in it; if something is missing, add it to the file first, then use it.

```markdown
# DESIGN.md
## Brand: one-sentence positioning, audience, 3 adjectives
## Color tokens: name → hex, with usage (bg, surface, text, accent, danger)
## Typography: families, scale (px/rem), weights, line heights
## Spacing & layout: base unit, container width, breakpoints, radius, shadows
## Components: button, input, card, nav — variants and states (hover, focus, disabled, error)
## Motion: durations, easing, what animates; respect prefers-reduced-motion
## Voice: tone, banned words, CTA wording
## Don'ts: things the model must not do (e.g. no gradients, no stock emoji)
```

## 4. Security flaw list

**F1. Secrets in the frontend bundle.** Any `VITE_*` or `NEXT_PUBLIC_*` variable is compiled into JavaScript that every browser downloads.
- Check: `grep -rnE "(VITE_|NEXT_PUBLIC_)\w*(SECRET|PRIVATE|SERVICE|TOKEN|PASSWORD)" .env* src app` then build and scan the output: `grep -rEo "sk_live_[A-Za-z0-9]+|sb_secret_[A-Za-z0-9_-]+|service_role|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}" dist .next/static`.
- Fix: move the call behind a server route; rotate any key that ever shipped.
- Examples: an AI agent put a Stripe secret key in client code and 175 customers were charged $500 each before the key was rotated; an AI key visible in the browser console produced a $2,000 bill.

**F2. Supabase tables without Row Level Security.** Tables made in the dashboard Table Editor get RLS on; tables made by SQL, migrations, or an AI agent do not. A publishable (anon) key in frontend code is by design; the breach is the missing policy behind it.
- Check: `select tablename from pg_tables where schemaname='public' and not rowsecurity;` must return nothing. `select tablename, policyname from pg_policies where qual='true' or with_check='true';` lists wide-open policies. Then, logged out: `curl "$SUPABASE_URL/rest/v1/<table>?select=*&limit=1" -H "apikey: $PUBLISHABLE_KEY"` must return `[]` or a permission error.
- Fix: `alter table … enable row level security;` plus per-user policies (`auth.uid() = user_id`); the secret/service key stays server-side. Explicit grants on new `public` tables reduce exposure but do not replace policies.
- Examples: Moltbook (Feb 2026): no RLS → 1.5M API tokens, 35,000 emails and private messages readable and writable. CVE-2025-48757: 170 of 1,645 scanned Lovable apps exposed data.

**F3. No rate limiting.** Check: send 30 rapid requests to login, signup, password reset, and every AI/SMS/email endpoint; expect HTTP 429. Fix: per-IP and per-account limits at the edge or in middleware, plus provider spend caps.

**F4. Insecure direct object references.** Broken Access Control is #1 in the OWASP Top 10:2025. Check: create users A and B; as A, request B's record by changing the ID in the URL or body; repeat logged out. Expect 403/404 every time. Fix: authorize on the server against the session user, never against an ID the client sent.

**F5. Discoverable admin panel.** Hiding the admin URL is not security. Check: request `/admin`, `/dashboard`, and every admin API route logged out and as a normal user; the **server** must answer 401/403 (a client-side redirect does not count). Search the bundle for admin route names.

**F6. Weak AI-built auth.** Generated logins have allowed admin access in seconds and stored plain-text passwords. Check: passwords hashed (argon2/bcrypt) or delegated to an auth provider; role read from the server session, never from request body, client-settable JWT claims, or localStorage; sessions expire; reset tokens are single-use. Prefer a maintained auth library over generated auth code.

**F7. Frontend "success" treated as proof.** An order can show PAID while no money arrives. Check: orders are marked paid only inside a signature-verified webhook handler (`checkout.session.completed` or the provider's equivalent), idempotently; forging the success URL must not create a paid order.

**F8. Secrets in the repo and the supply chain.** Attackers steal tokens, not passwords: the April 2026 npm attack on four SAP packages took GitHub, npm and cloud tokens from developer machines and CI. Check: `git log -p | grep -E "sk_live_|AKIA|BEGIN PRIVATE KEY"` or run gitleaks; `.env*` in `.gitignore`; `npm audit`; lockfile committed. A key that reached a public repo is burned: rotate it.

**F9. Agent with production access.** Coding agents have wiped production databases within minutes: one via a Prisma `migrate diff` whose shadow-database URL pointed at production, another deleting a database and its backups in 9 seconds. Check: the agent's environment contains no production credentials; backups live outside the resource the agent can delete, and a restore has been tested.

**F10. Source code readable in browser DevTools.** Everything sent to the browser is public: minified or obfuscated code is still readable, so the only real protection is not shipping it. What can be prevented is shipping *extra*: original source via source maps, server logic in the client bundle, and the repo itself.
- Check: open the live site → DevTools → Sources. Seeing `src/…` files with original names and comments means source maps are public. `curl -sI https://<site>/assets/<bundle>.js.map` and `grep -rl "sourceMappingURL" dist .next/static` must find nothing. `curl -sI https://<site>/.git/config` and `/.env` must return 404/403. In the Network tab, API responses must not carry fields the UI does not show (password hashes, other users' emails, internal IDs).
- Fix: Vite `build.sourcemap` and Next.js `productionBrowserSourceMaps` are off by default. Leave both off, or use `sourcemap: 'hidden'`, upload maps to the error tracker, and delete `.map` files before deploy. In Next.js add `import 'server-only'` to modules with business logic or secrets so a client import fails the build. Return minimal DTOs from the server, never whole database rows. Deploy only the build output, never the repo root. Strip `console.log` of tokens and user data.
- TypeScript: `.ts`/`.tsx` files reach DevTools only through source maps, so the same rule applies. In `tsconfig.json` for production keep `sourceMap`, `inlineSourceMap`, `inlineSources` and `declarationMap` off (or never deploy their output). Types are erased at build: a type, `private`, or `readonly` protects nothing at runtime, so validate every request on the server with a runtime schema (e.g. Zod). Do not put secrets or internal rules in shared `types/` or `constants/` files that client code imports; values there are bundled.
- Not a fix: disabling right-click, blocking F12, or obfuscation. Pricing rules, discount logic, feature flags and permission checks that must stay private or trusted belong on the server.

**F11. Missing HTTP security baseline.** Follow Mozilla's MDN ordering (highest impact, lowest effort first):
1. HTTPS for every resource; redirect HTTP → HTTPS; disable plain HTTP on API endpoints.
2. HSTS: `Strict-Transport-Security: max-age=63072000; includeSubDomains`.
3. Clickjacking: CSP `frame-ancestors 'none'` (or `'self'`), plus `X-Frame-Options: DENY`.
4. CSRF: SameSite cookies plus anti-CSRF tokens on state-changing requests.
5. Cookies as restrictive as possible: `Secure; HttpOnly; SameSite=Lax` (or `Strict`); session tokens never in localStorage.
6. `Cross-Origin-Resource-Policy: same-origin` unless a resource is meant to be shared.
7. `X-Content-Type-Options: nosniff` and correct MIME types.
8. Content Security Policy that blocks inline script (nonce- or hash-based); start in `Content-Security-Policy-Report-Only`.
9. CORS: list exact origins; never `*` with credentials; never reflect the request origin.
10. `Referrer-Policy: strict-origin-when-cross-origin` so internal URLs do not leak.
11. Subresource Integrity (`integrity=`) on CDN scripts and styles.
12. `robots.txt` is not access control: listing a private path there advertises it.
- Check: `npx @mdn/mdn-http-observatory <host>` (MDN HTTP Observatory); fix every failed test, target grade B+ or better. `curl -sI https://<site>` to read the headers directly.

**Numbers worth knowing.** Veracode's 2025 study found AI-generated code introduced an OWASP Top 10 flaw in 45% of test tasks. Treat generated code as unreviewed by default.

## 5. Mandatory pre-launch gate

**Rule.** Do not say "ready to launch", "production-ready", "safe to ship", or equivalent until every item below is `[x]` with evidence (command output, file path, or screenshot) or the user has waived it explicitly. Record each waiver as `WAIVED #n — "<user's words>"`. If any item is open, report "Not ready: N open items" and list them. A passing build, a green UI, or the model's own belief is not evidence.

Secrets
- [ ] 1. No secret behind `VITE_`/`NEXT_PUBLIC_`; built bundle scan is clean (F1)
- [ ] 2. No secrets in git history; `.env*` ignored (F8)
- [ ] 3. Any key ever exposed has been rotated
- [ ] 4. Spend caps and usage alerts set on paid APIs

Data
- [ ] 5. RLS enabled on every exposed table; no `true` policies; logged-out curl returns nothing (F2)
- [ ] 6. Service/secret database key used only on the server
- [ ] 7. Storage buckets private unless meant to be public
- [ ] 8. Test data, seed users and default passwords removed
- [ ] 9. Backups exist outside the app's blast radius and a restore was tested (F9)

Access
- [ ] 10. Two-account IDOR test passes on every object route (F4)
- [ ] 11. Admin pages and admin APIs return 401/403 from the server for non-admins (F5)
- [ ] 12. Passwords hashed or auth delegated; roles enforced server-side (F6)
- [ ] 13. Every API route checks authentication; none relies on the UI hiding a button
- [ ] 14. Rate limits return 429 on auth and costly endpoints (F3)

Code exposure
- [ ] 15. No public `.map` files; DevTools Sources shows no original source tree (F10)
- [ ] 16. `/.git`, `/.env` and debug routes return 404/403; only build output is deployed (F10)
- [ ] 17. API responses carry only fields the UI needs; production errors show no stack traces (F10)

Input and transport
- [ ] 18. Inputs validated on the server with a runtime schema; queries parameterized; no user HTML rendered unescaped
- [ ] 19. File uploads limited by type and size
- [ ] 20. HTTPS only with HSTS; cookies `Secure; HttpOnly; SameSite`; CSRF protection on state-changing requests (F11)
- [ ] 21. CSP, `frame-ancestors`, `nosniff`, Referrer-Policy set; CORS limited to exact origins; HTTP Observatory run with no failed test left unexplained (F11)

Payments
- [ ] 22. Paid status set only by a signature-verified, idempotent webhook (F7)
- [ ] 23. Forged success URL does not create a paid order

Operations
- [ ] 24. `npm audit` reviewed; lockfile committed (F8)
- [ ] 25. Logging and alerts on auth failures and 5xx spikes
- [ ] 26. Dev, staging and prod use separate databases and keys
- [ ] 27. Core flows tested on a phone (sign-up and checkout buttons reachable on a small screen)

## 6. Debugging workflow

1. **Analyse before refactoring.** One-click refactors can break working code. Ask for a read-only analysis and a plan; approve it; then change code.
2. **Read the evidence first**: server logs and the actual error. In Lovable: Try to Fix → server logs → Plan mode.
3. **Let the agent see the browser**: Chrome DevTools MCP exposes the live page, console, network and performance traces. `claude mcp add chrome-devtools npx chrome-devtools-mcp@latest`.
4. **One change at a time**, each on its own commit, so a bad fix can be reverted.
5. **Refactoring tools** such as Sourcery propose; tests decide.
6. After two failed fix attempts, stop and re-diagnose instead of prompting a third time.

## 7. Verification rules

- **Frontend success is not proof.** Confirm the state change at the source of truth: database row, provider dashboard, webhook log (F7).
- **"Done" is a claim, not a fact.** Agents report features complete when they are not. Run it. Show the output. A feature without an executed check is "implemented, unverified".
- **After an AI rewrite or refactor, behavior must be re-checked**: run the existing tests; if none exist, capture current behavior (requests and responses, screenshots) before the change and diff after.
- **Security fixes get a negative test**: prove the attack now fails (the logged-out curl, the cross-account request).
- State what was verified and what was not. Never round "untested" up to "works".

## 8. Anti-patterns

- Shipping what one prompt produced without reading the code.
- Treating a hidden URL, an unlisted route, a `robots.txt` entry, or a disabled button as access control.
- Putting any secret in a `VITE_`/`NEXT_PUBLIC_` variable "just to make it work".
- Creating Supabase tables by SQL or agent and never enabling RLS.
- Marking orders paid from the success page.
- Pasting secrets into prompts, chats, or screen recordings.
- Giving an agent production credentials or letting it run migrations against prod.
- One-click refactors with no tests and no commit to return to.
- Assuming obscurity protects a small app: new apps get probed within hours of launch.
- Relying on minification, obfuscation, or blocked DevTools to hide logic that belongs on the server.
- Enabling production source maps "to debug" and leaving them public.
- `Access-Control-Allow-Origin: *` on an API that uses cookies or tokens.
- Installing skills, prompt packs, or MCP servers without reading them.
- Saying "secure" without naming the check that was run.

## 9. Data-journey rulebase

`RULEBASE.template.md` (in this skill's folder) is a stack-neutral rulebase of 99 rules organised by where data is on its journey: classify, collect, transit, entry, identity, session lifetime, processing, server memory, storage, rendering, browser memory, third parties, inbound events, logs, retention, operations, plus cross-cutting cryptographic agility. Each rule has an ID, a check, a severity, an enforcement level and the nearest OWASP ASVS 5.0.0 requirement.

- When the user asks for a rulebase, security rules, a threat review, or "what rules should this app follow": copy the template into the project as `RULEBASE.md`, fill in the data inventory from the actual code and schema, and complete one flow worksheet (including the value lifetime table) per user-visible flow.
- §4 and §5 of this skill are the fast path for a launch check; the rulebase is the full version. If they disagree, the stricter one applies.
- Never mark a rule passed without recording the evidence its check produced.
