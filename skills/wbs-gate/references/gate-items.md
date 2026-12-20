# Gate items

<!-- Moved verbatim from the original SKILL.md §5. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

### Secrets
- [ ] 1. No secret behind `VITE_`/`NEXT_PUBLIC_`; built bundle scan is clean (F1)
- [ ] 2. No secrets in git history; `.env*` ignored (F8)
- [ ] 3. Any key ever exposed has been rotated
- [ ] 4. Spend caps and usage alerts set on paid APIs

### Data
- [ ] 5. RLS enabled on every exposed table; no `true` policies; logged-out curl returns nothing (F2)
- [ ] 6. Service/secret database key used only on the server
- [ ] 7. Storage buckets private unless meant to be public
- [ ] 8. Test data, seed users and default passwords removed
- [ ] 9. Backups exist outside the app's blast radius and a restore was tested (F9)

### Access
- [ ] 10. Two-account IDOR test passes on every object route (F4)
- [ ] 11. Admin pages and admin APIs return 401/403 from the server for non-admins (F5)
- [ ] 12. Passwords hashed or auth delegated; roles enforced server-side (F6)
- [ ] 13. Every API route checks authentication; none relies on the UI hiding a button
- [ ] 14. Rate limits return 429 on auth and costly endpoints (F3)

### Code exposure
- [ ] 15. No public `.map` files; DevTools Sources shows no original source tree (F10)
- [ ] 16. `/.git`, `/.env` and debug routes return 404/403; only build output is deployed (F10)
- [ ] 17. API responses carry only fields the UI needs; production errors show no stack traces (F10)

### Input and transport
- [ ] 18. Inputs validated on the server with a runtime schema; queries parameterized; no user HTML rendered unescaped
- [ ] 19. File uploads limited by type and size
- [ ] 20. HTTPS only with HSTS; cookies `Secure; HttpOnly; SameSite`; CSRF protection on state-changing requests (F11)
- [ ] 21. CSP, `frame-ancestors`, `nosniff`, Referrer-Policy set; CORS limited to exact origins; HTTP Observatory run with no failed test left unexplained (F11)

### Payments
- [ ] 22. Paid status set only by a signature-verified, idempotent webhook (F7)
- [ ] 23. Forged success URL does not create a paid order

### Operations
- [ ] 24. `npm audit` reviewed; lockfile committed (F8)
- [ ] 25. Logging and alerts on auth failures and 5xx spikes
- [ ] 26. Dev, staging and prod use separate databases and keys
- [ ] 27. Core flows tested on a phone (sign-up and checkout buttons reachable on a small screen)

### AI features
<!-- Added in version 2. -->
- [ ] 28. Every LLM-calling route passes the direct and indirect injection tests, re-authorises each tool call as the user, escapes model output, and has a spend cap (F12); or N/A with evidence that no route calls an LLM
