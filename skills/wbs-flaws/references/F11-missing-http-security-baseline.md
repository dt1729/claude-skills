# F11. Missing HTTP security baseline

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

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
