# Web App Rulebase — Data Journey Template

Stack-neutral. Rules follow data from the moment it is classified, through the browser, the wire, server memory, storage and back out, down to the variables and objects that hold it. Fill in the `<…>` parts; delete rules that cannot apply and record why.

## How to use

1. Fill in the **data inventory** (§1). A data item that is not in the inventory may not be collected.
2. List the app's **flows** (§2) and complete one **flow worksheet** (§5) per flow, including its **value lifetime table**.
3. Apply the **rules** (§4) at every stage a flow touches. Each rule has a check; a rule without a passed check is open.
4. Run the **gate** (§6) before launch and after any change to a flow.

**Lvl** (enforcement): **A** = agent/developer follows it while writing code · **T** = types, linter or CI refuse a violation · **L** = tested against the running app. Move rules from A toward T and L over time.

**Sev**: **B** blocker (no launch) · **H** high (fix or waive in writing) · **M** medium (schedule).

**ASVS**: nearest requirement in OWASP ASVS 5.0.0. It shows where to read further; it is not a claim that the rule fully satisfies that requirement. `—` means ASVS has no close equivalent.

## 1. Data inventory

Classes: **Public** (anyone may see) · **Internal** (not secret, not for users) · **Personal** (identifies a person) · **Sensitive** (payment, health, government ID, precise location, private content) · **Secret** (credentials, keys, tokens — never application data, never readable by browser script).

| Data item | Class | Enters at | Stored in | Who may read | Who may change | Leaves to | Kept for |
|---|---|---|---|---|---|---|---|
| `<email>` | Personal | `<sign-up form>` | `<users store>` | owner, admin | owner | `<email provider>` | `<account life + 30d>` |
| `<session token>` | Secret | `<login>` | `<session store>` | server only | server only | browser cookie | `<idle 30m / max 12h>` |
| `<…>` | | | | | | | |

## 2. Flows and trust boundaries

A flow is one user-visible journey, e.g. sign up, log in, reset password, create `<record>`, upload file, checkout, admin edits user, export data, log out, delete account.

Trust boundaries — data crossing one is untrusted until checked on the receiving side:
- **TB1** Browser → Server
- **TB2** Server → Datastore
- **TB3** Server → Third party (outbound)
- **TB4** Third party → Server (inbound events, webhooks)
- **TB5** Server → Browser (responses, rendered pages, shipped code)
- **TB6** Human or agent → Production (deploys, consoles, migrations)
- **TB7** Inside one runtime: request ↔ request on the server; script ↔ script, tab ↔ tab, frame ↔ frame in the browser

## 3. Journey stages

`S0 Classify → S1 Collect → S2 Transit → S3 Entry → S4 Identity & authorization → S5 Session lifetime → S6 Validate & process → S7 Server memory → S8 Store → S9 Return & render → S10 Browser memory → S11 Outbound → S12 Inbound events → S13 Logs → S14 Retain & delete → S15 Operate`

Cross-cutting: `X1 Cryptographic agility` applies wherever a key, certificate, signature or encrypted channel protects any stage above.

## 4. Rules

### S0 Classify
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| CL-1 | Every data item has a class, an owner and a retention period in §1. | Compare stored fields against §1; no unlisted field. | H | A | V14.1.1 |
| CL-2 | Collect only what a named feature needs. | Each field maps to a feature; remove the rest. | M | A | V14.1.2 |
| CL-3 | Secrets are configuration, never application data or source code. | Secret scan of repo and history is clean. | B | T | V13.3.1 |

### S1 Collect (in the browser)
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| IN-1 | Nothing of class Secret exists in client code, client-readable config, or anything the browser downloads. | Scan built client output for key patterns; inspect browser developer tools. | B | T, L | V13.3.1 |
| IN-2 | Client-side validation is for usability only; it is never the control. | Submit invalid data directly to the server, bypassing the UI; server rejects. | B | L | V2.2.2 |
| IN-3 | Personal and Sensitive data is not placed in URLs or written to browser storage. | Inspect storage and address bar across each flow. | H | L | V14.2.1, V14.3.3 |
| IN-4 | Third-party scripts and analytics on a page receive no Personal or Sensitive data from it. | Inspect outgoing requests on pages with forms. | H | L | V14.2.3 |

### S2 Transit
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| TR-1 | Encrypted transport only; plain HTTP redirects (pages) or is refused (APIs); strict-transport policy set. | Request over HTTP; inspect response headers. | B | L | V12.2.1, V3.4.1, V4.1.2 |
| TR-2 | Session cookies are secure, unreadable by script, and same-site restricted. | Inspect cookie attributes. | B | L | V3.3.1, V3.3.2, V3.3.4 |
| TR-3 | No Personal, Sensitive or Secret data in query strings or referrers. | Review URLs in each flow; referrer policy set. | H | L | V14.2.1, V3.4.5 |

### S3 Entry (server edge)
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| EN-1 | Every endpoint requires authentication unless it is on the public list: `<list>`. | Call every endpoint logged out; only listed ones answer. | B | L | V8.2.1 |
| EN-2 | Rate limits on authentication, account recovery, and any endpoint that costs money or sends messages. | Burst requests; receive a throttling response. | B | L | V6.3.1, V2.4.1 |
| EN-3 | State-changing requests are protected against cross-site forgery. | Replay a request from another origin without the token; refused. | H | L | V3.5.1, V3.5.3 |
| EN-4 | Cross-origin access lists exact origins; never wildcard with credentials. | Send a foreign origin; not reflected. | H | L | V3.4.2 |
| EN-5 | Request size, file type and file size are limited. | Send oversize and wrong-type input; refused. | H | L | V5.2.1, V5.2.2 |

### S4 Identity & authorization
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| AZ-1 | Identity comes only from the server-verified session, never from a client-supplied ID, role, or flag. | Alter IDs and roles in a request; no effect. | B | L | V7.2.1, V8.3.1 |
| AZ-2 | Every read and write checks that this user may act on this specific object. | Two-account test: user A requests user B's objects on every route; refused. | B | L | V8.2.2 |
| AZ-3 | Admin and privileged actions are enforced on the server; a hidden URL or hidden button is not a control. | Call admin endpoints as a normal user and logged out; refused by the server. | B | L | V8.2.1, V8.3.1 |
| AZ-4 | Deny by default: a new endpoint or table is inaccessible until a documented rule grants access. | Add a dummy resource; it is not reachable. | H | A | V8.1.1 |
| AZ-5 | Passwords: minimum length enforced, any characters allowed, checked against common-password lists; no default accounts. | Try a short and a top-list password; rejected. | H | L | V6.2.1, V6.2.4, V6.3.2 |
| AZ-6 | Password reset uses a single-use, expiring, random token and does not bypass multi-factor authentication. | Reuse a reset link; refused. | B | L | V6.4.1, V6.4.3 |

### S5 Session lifetime
The session is itself data with a journey: created at login, carried by the browser, checked on every request, destroyed at logout or expiry. Document the numbers here: **idle timeout `<n min>`**, **absolute lifetime `<n h>`**, **concurrent sessions allowed `<n>`**.

| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| SE-1 | Every request's session token is verified by the server; the browser's belief that it is logged in counts for nothing. | Call an endpoint with a forged or edited token; refused. | B | L | V7.2.1 |
| SE-2 | Session tokens are generated per login with a secure random source; a static key or user ID is never a session. | Compare tokens across logins; unpredictable, never reused. | B | L | V7.2.2, V7.2.3 |
| SE-3 | Login and re-authentication issue a new token and end the old one. | Capture the pre-login token; unusable after login. | B | L | V7.2.4 |
| SE-4 | Idle timeout and absolute lifetime are documented above and enforced on the server. | Wait past each limit; next request requires login. | H | L | V7.1.1, V7.3.1, V7.3.2 |
| SE-5 | Logout and expiry end the session on the server; the old token cannot be replayed. | Log out, replay the saved token; refused. | B | L | V7.4.1 |
| SE-6 | Disabling or deleting an account ends all its sessions; changing a password or factor offers to end the others. | Disable an account with a live session; next request refused. | H | L | V7.4.2, V7.4.3 |
| SE-7 | Changing email, password or factors requires fresh authentication. | Attempt the change in an old session; re-login demanded. | H | L | V7.5.1 |
| SE-8 | Self-contained tokens are signature-checked against an algorithm allowlist and rejected outside their validity window. | Send an expired token and one with an altered algorithm; refused. | B | L | V9.1.1, V9.1.2, V9.2.1 |
| SE-9 | When a session ends, the browser's copy of authenticated data ends too (see BM-4). | After logout, back button and storage show nothing. | H | L | V14.3.1 |

### S6 Validate & process
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| PR-1 | All input is validated on the server against a schema (type, length, range, format). | Fuzz each field; server rejects with a safe error. | B | T, L | V2.2.1, V2.2.2 |
| PR-2 | Data never becomes code: queries are parameterized; no input reaches a shell, template, or dynamic evaluation. | Injection test strings on every input. | B | T, L | V1.2.4, V1.2.5, V1.3.2 |
| PR-3 | Values that matter (price, quantity, discount, balance, role, ownership) are computed on the server from trusted data. | Tamper with these values in a request; server ignores them. | B | L | V2.2.2, V8.3.1 |
| PR-4 | Writable fields are an allowlist; extra fields in a request are dropped. | Add `role`, `owner_id`, `is_admin` to an update; unchanged. | B | L | V15.3.3 |
| PR-5 | Multi-step flows cannot be entered midway or have steps skipped. | Jump straight to the final step; refused. | H | L | V2.3.1 |

### S7 Server memory (variables and objects)
While data is being processed it lives in variables, objects, caches and buffers. This stage governs their scope, type and lifetime.

| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| MM-1 | Secret and Sensitive values live in the narrowest scope for the shortest time: local to the function that needs them, never in globals, module-level variables, static fields or long-lived singletons. | Search for module-level and static mutable state; review each hit. | H | T | V11.7.2 |
| MM-2 | No per-user data in state shared between requests. Anything outliving one request is keyed by user or tenant and re-authorized on read. | Two users in parallel; neither sees the other's data. Review memoization and module caches. | B | A, L | V15.4.1, V8.4.1 |
| MM-3 | Server-side caches do not hold Sensitive data, or hold it keyed per user with an expiry and are purged on logout or deletion. | Inspect cache contents after a flow and after logout. | H | L | V14.2.2 |
| MM-4 | Secret and Sensitive values are wrapped in a type that redacts itself when printed, logged or serialized; reading the raw value takes an explicit call. | Log and serialize a wrapped value in a test; output is redacted. | H | T | V16.2.5, V14.1.2 |
| MM-5 | Untrusted input, validated data, stored records and outgoing views are different types. A stored record cannot be returned where a view is expected. | Compile or lint fails when a record is returned from a handler. | H | T | V15.3.1, V2.2.2 |
| MM-6 | Security decisions use strict types and strict comparison; no implicit conversion. | Send `"0"`, `0`, `null`, `[]`, `{}` where an ID or flag is expected. | H | T, L | V15.3.5 |
| MM-7 | Objects built from input cannot alter shared structures: no merging untrusted objects into configuration, prototypes or class definitions. | Send keys such as `__proto__` and `constructor`; no effect. | H | T, L | V15.3.6 |
| MM-8 | Untrusted data is deserialized only into an allowlist of plain types. | Send a payload naming an unexpected type; refused. | B | L | V1.5.2 |
| MM-9 | Check-then-act on permissions, balances or stock is atomic (transaction or lock), so two simultaneous requests cannot both pass. | Fire the same request concurrently; one succeeds. | H | L | V15.4.2, V2.3.3, V2.3.4 |
| MM-10 | Where the language allows it, secrets are held in mutable buffers and overwritten after use. Where strings are immutable and memory is garbage-collected this cannot be guaranteed: minimise copies and lifetime instead (MM-1) and do not claim otherwise. | Review how each secret is read, copied, and released. | M | A | V11.7.2 |
| MM-11 | Native or unmanaged code uses bounds-checked operations and releases memory without leaving dangling references. | Static analysis and sanitizers in CI. | H | T | V1.4.1, V1.4.3 |
| MM-12 | Production does not expose memory: no debug mode, heap or crash dumps, profilers or inspection endpoints reachable from outside; dumps that are kept are access-controlled and treated as Secret. | Probe debug and diagnostics paths; review dump settings. | B | L | V13.4.2, V13.4.5 |

### S8 Store
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| ST-1 | A client can never reach the datastore without a per-row access rule in between. | Query the datastore API directly with client credentials, logged out; no rows. | B | L | V8.2.2, V8.3.1 |
| ST-2 | Passwords are stored only with a slow, salted password-hashing function, or authentication is delegated. | Inspect stored credential format. | B | A | V11.4.2 |
| ST-3 | Sensitive data is encrypted at rest; file storage is private by default. | Request a stored file URL logged out; refused. | H | L | V14.2.4 |
| ST-4 | Development, staging and production use separate stores and separate credentials. | Compare configuration; no shared credential. | B | A | — |
| ST-5 | Each service credential has the least privilege its job needs. | Review grants; the app runtime cannot drop or alter schema. | H | A | V13.3.2 |

### S9 Return & render
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| OUT-1 | Responses contain only the fields the view needs (allowlist), never whole records. | Read raw responses in each flow; no extra fields, no other users' data. | B | L | V15.3.1 |
| OUT-2 | User-supplied content is encoded for its output context; raw HTML from users is sanitized or never rendered. | Store a script payload; it displays as text. | B | L | V1.2.1, V1.3.1 |
| OUT-3 | Errors shown to users reveal no stack trace, query, path, or version. | Trigger errors in production mode. | H | L | V16.5.1 |
| OUT-4 | Only built output is served: no original source, source maps, repository metadata, config or backup files. | Request map files, repository and environment paths; not found. | B | T, L | V13.4.1, V13.4.7 |
| OUT-5 | Content security policy, framing protection and content-type protection are set; responses with Sensitive data are marked not to be cached. | Header scan; inspect cache headers on authenticated pages. | H | L | V3.4.3, V3.4.4, V3.4.6, V14.3.2 |
| OUT-6 | Logic that must stay private or trusted is not shipped to the browser. | Review client bundle for pricing, permission and feature-gating logic. | H | A | V8.3.1 |

### S10 Browser memory (variables, objects, storage)
The browser is a runtime the user and every script on the page can inspect. Assume anything script can read, an attacker's injected script can read too.

| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| BM-1 | The session token is never readable by script: not in a variable, not in browser storage; it travels only in a script-inaccessible cookie. | Search client code and storage for the token; read `document.cookie`. | B | L | V3.3.4, V14.3.3 |
| BM-2 | Sensitive values held by script stay in function or module scope: never on the global object, never in a state store that is persisted or rehydrated from storage. | Inspect the global object and persisted state in developer tools. | H | L | V14.3.3 |
| BM-3 | State serialized into the page for the client (inline data, hydration payloads) is readable in page source: it contains only what the view shows. | View source on authenticated pages; no hidden fields or other users' data. | B | L | V15.3.1, V3.5.7 |
| BM-4 | On logout or timeout, clear in-memory state, browser storage, caches, offline/worker caches and the back/forward cache; tell the browser to clear site data. | Log out, press back, inspect storage and caches; nothing remains. | H | L | V14.3.1, V14.3.2 |
| BM-5 | Sensitive values are never written to the console, error-report breadcrumbs, the URL or history state. | Run each flow with the console and network panel open. | H | L | V14.2.1, V14.2.3 |
| BM-6 | Messages between windows, frames and workers are accepted only from expected origins and validated like any input. | Post a message from a foreign origin; ignored. | H | L | V3.5.5 |
| BM-7 | Every script on a page shares its memory. Third-party scripts are restricted by policy and integrity checks, and absent from pages that handle Sensitive data. | List scripts loaded on sensitive pages; each is justified. | H | L | V3.4.3, V3.6.1, V14.2.3 |
| BM-8 | Sensitive form fields are masked and their values dropped from script state once submitted. | Submit, then inspect component state. | M | L | V6.2.6 |
| BM-9 | Client code uses only supported platform features and avoids dynamic evaluation of strings as code. | Search for evaluation of strings; policy blocks it. | H | T | V3.7.1, V1.3.2 |

### S11 Outbound (third parties)
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| TP-1 | Every third party that receives data is listed in §1 with what it receives; outbound destinations are an allowlist. | Compare outbound calls in code against §1. | H | A | V13.2.4, V15.1.2 |
| TP-2 | Send the minimum; no Secret, and no Personal or Sensitive data a provider does not need — including AI model providers. | Review each outbound payload. | H | A | V14.2.3 |
| TP-3 | Third-party credentials live on the server in a secret manager; paid services have spend caps and alerts. | Client scan (IN-1); caps visible in provider settings. | B | A | V13.3.1 |
| TP-4 | Dependencies are pinned, audited, from the expected registry, and updated within a set time. | Dependency audit in CI. | H | T | V15.2.1, V15.2.4 |

### S12 Inbound events
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| WH-1 | Every inbound event is authenticated (signature or shared secret) before use. | Send an unsigned event; refused. | B | L | V4.1.5 |
| WH-2 | Handlers are idempotent and reject stale or replayed events. | Send the same event twice; one effect. | H | L | — |
| WH-3 | Important state (paid, verified, approved) changes only on a verified server-side event, never on a browser redirect or client message. | Visit the success page directly; state unchanged. | B | L | V2.3.1 |

### S13 Logs & telemetry
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| LG-1 | Logs, traces and error reports contain no Secret data, passwords, tokens, or full Sensitive values (MM-4 makes this automatic). | Search logs for known test secrets after a test run. | B | T | V16.2.5 |
| LG-2 | Security events are logged: sign-in attempts, access denials, privilege changes, admin actions. | Trigger each; find the entry. | H | L | V16.3.1, V16.3.2 |
| LG-3 | Logs are access-controlled, shipped off the app host, have a retention period, and raise alerts on spikes. | Review access list, retention setting, one test alert. | M | A | V16.4.2, V16.4.3 |

### S14 Retain & delete
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| RT-1 | Backups exist outside anything the app or everyday operator credentials can delete; a restore has been tested. | Restore to a scratch environment; record the date. | B | A | — |
| RT-2 | Each class has a retention period and something enforces it automatically. | Find data older than its period; none. | M | A | V14.2.7 |
| RT-3 | A user can have their data deleted; deletion covers the primary store, caches and sessions, and is documented for backups and third parties. | Delete a test account; search every store in §1. | H | L | V14.2.4, V7.4.2 |
| RT-4 | No test data, seed accounts, or default passwords in production. | Query for known test records. | B | L | V6.3.2 |

### S15 Operate (people and agents)
| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| OP-1 | No production credential on a developer machine or in an AI agent's environment. | Inspect environment and config of each. | B | A | V13.3.2 |
| OP-2 | Destructive operations (schema changes, deletes, volume removal) on production need a named human's approval. | Review deploy and migration process. | B | A | V2.3.5 |
| OP-3 | Secrets live in a secret manager; any exposed secret is rotated, not just removed. | Rotation log for each past exposure. | B | A | V13.3.1, V13.3.4 |
| OP-4 | A change is "done" only when its check has been executed and the output recorded. | Each completed item links to evidence. | H | A | — |
| OP-5 | Third-party code, prompts, skills and tools are read before they are installed or run. | Review record per addition. | M | A | — |

### X1 Cryptographic agility (cross-cutting)
Every boundary above relies on some algorithm. This stage makes sure any one of them can be replaced quickly if it is weakened, whether by a proven break or a credible warning. It is ordinary good practice and does not depend on any particular rumour being true.

Scope notes, so the rules are not over-read:
- A break of one public-key family does not touch symmetric encryption or hashing; data encrypted at rest with a strong symmetric cipher stays protected.
- Moving from RSA to elliptic-curve algorithms helps only against a break specific to factoring. A large quantum computer would break both; only hybrid post-quantum key exchange and symmetric cryptography hedge that case.
- Your own certificate chain is not the whole exposure: browsers trust many certificate authorities, so a forged certificate from any trusted one would be accepted. Monitoring (CR-9) is the control you have.

| ID | Rule | Check | Sev | Lvl | ASVS |
|---|---|---|---|---|---|
| CR-1 | A cryptographic inventory lists every key, certificate and algorithm and where it is used: transport, remote administration, session and API tokens, webhooks, code and update signing, email, storage. | Inventory exists and matches a scan of configuration and code. | H | A | V11.1.2 |
| CR-2 | Algorithms, key sizes and key identifiers are configuration, not hard-coded; any one can be swapped without rewriting application logic. | Change the token-signing algorithm in a test environment by configuration alone. | H | A, T | V11.2.2 |
| CR-3 | A written migration plan names the replacement for each algorithm in the inventory, including a post-quantum path. | Plan exists; each inventory row has a successor. | M | A | V11.1.4 |
| CR-4 | Key exchange always has forward secrecy; static-key transport (a long-term key directly encrypting session secrets) is disabled. | Scan the endpoint's accepted key exchanges; none without forward secrecy. | B | L | V12.1.2 |
| CR-5 | The newest transport-security version is preferred, and hybrid post-quantum key exchange (classical elliptic-curve plus a standardised lattice KEM) is enabled wherever both ends support it. | Handshake test shows the newest version and the hybrid group negotiated. | H | L | V12.1.1, V11.6.2 |
| CR-6 | Signed tokens are verified against an algorithm allowlist with keys from pre-configured sources; signing keys can be rotated and old tokens invalidated within `<n hours>`; token lifetimes are short. | Rotate the signing key in staging; old tokens refused. | B | L | V9.1.2, V9.1.3 |
| CR-7 | Remote-administration keys, for users and hosts, use current elliptic-curve algorithms; algorithms on the "at risk" list in the inventory are disabled on servers, not merely unused. | List accepted host and user key types on each server. | H | L | V12.3.1 |
| CR-8 | Dependencies and updates are pinned by content hash, so integrity does not rest on a signature algorithm alone. | Lockfile contains hashes; install fails on mismatch. | H | T | V15.2.4 |
| CR-9 | Certificate issuance for your domains is monitored through public transparency logs; unexpected certificates raise an alert. | Issue a test certificate; alert fires. | H | L | — |
| CR-10 | Secrets that ever travelled over a channel without forward secrecy, or in encrypted email, are listed so they can be rotated first if that channel's algorithm fails. | List exists; each entry has a rotation procedure. | M | A | V11.1.1 |
| CR-11 | All primitives give at least 128-bit security; data at rest uses authenticated symmetric encryption. | Compare inventory against this floor. | H | A | V11.2.3 |
| CR-12 | Only vetted cryptographic libraries are used; no home-made algorithms or protocols, including as an emergency response. | Search code for custom cryptographic routines. | B | T | V11.2.1 |
| CR-13 | An emergency rotation drill has been run: all keys and certificates of one algorithm family replaced within `<n hours>`. | Record of the last drill and its duration. | M | A | V11.1.1 |

## 5. Flow worksheet (copy per flow)

**Flow:** `<name>` · **Actor:** `<anonymous | user | admin | system>` · **Data classes involved:** `<…>`

| Stage | What happens to the data here | Boundary | Rules that apply | Evidence | Status |
|---|---|---|---|---|---|
| S1 Collect | `<…>` | — | IN-1…4 | `<link/output>` | open |
| S2 Transit | | TB1 | TR-1…3 | | |
| S3 Entry | | TB1 | EN-1…5 | | |
| S4 Identity & authorization | | | AZ-1…6 | | |
| S5 Session lifetime | | | SE-1…9 | | |
| S6 Validate & process | | | PR-1…5 | | |
| S7 Server memory | | TB7 | MM-1…12 | | |
| S8 Store | | TB2 | ST-1…5 | | |
| S9 Return & render | | TB5 | OUT-1…6 | | |
| S10 Browser memory | | TB7 | BM-1…9 | | |
| S11 Outbound | | TB3 | TP-1…4 | | |
| S12 Inbound events | | TB4 | WH-1…3 | | |
| S13 Logs | | | LG-1…3 | | |
| S14 Retain & delete | | | RT-1…4 | | |
| X1 Cryptographic agility | `<which keys/algorithms protect this flow>` | all | CR-1…13 | | |

**Value lifetime table** — one row per Personal, Sensitive or Secret value in this flow, on each side:

| Value | Runtime | Created when | Held in (variable / object / store) | Scope | Copies made (cache, log, serialized state, third party) | Destroyed when | Rules |
|---|---|---|---|---|---|---|---|
| `<password>` | browser | typed | form field state | component | none | on submit | BM-8 |
| `<password>` | server | request parsed | local variable | handler function | none; hashed immediately | end of request | MM-1, MM-4, ST-2 |
| `<session token>` | browser | login response | script-inaccessible cookie | origin | none | logout / expiry | BM-1, SE-5 |
| `<…>` | | | | | | | |

Questions to answer for every flow:
1. What is the most sensitive item in this flow, and where is the first point it could leak?
2. At each boundary, what does the receiving side check, and what happens if the sender lies?
3. Which value in this flow would an attacker most want to change, and where is it computed?
4. If this flow's output were shown to the wrong user, what stops it?
5. For each sensitive value: which variable holds it, how long does it live, and what else could read that memory?
6. When the session ends, what is left behind in the browser and on the server?

## 6. Gate

- Launch is blocked while any **B** rule is open on any flow.
- An **H** rule may be waived only in writing: `WAIVED <ID> on <flow> — <who>, <date>, <reason>, <review date>`.
- Evidence is command output, a test result, or a screenshot. A passing build or "it works" is not evidence.
- Re-run the worksheet for a flow whenever its data, endpoints, session settings, or third parties change.
- New rule needed? Add it at the stage where the data is, with an ID, a check, a severity, a level and the nearest ASVS requirement.
