# F3. No rate limiting

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

**F3. No rate limiting.** Check: send 30 rapid requests to login, signup, password reset, and every AI/SMS/email endpoint; expect HTTP 429. Fix: per-IP and per-account limits at the edge or in middleware, plus provider spend caps.
