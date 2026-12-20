# F4. Insecure direct object references

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

**F4. Insecure direct object references.** Broken Access Control is #1 in the OWASP Top 10:2025. Check: create users A and B; as A, request B's record by changing the ID in the URL or body; repeat logged out. Expect 403/404 every time. Fix: authorize on the server against the session user, never against an ID the client sent.
