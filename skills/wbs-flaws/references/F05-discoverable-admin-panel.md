# F5. Discoverable admin panel

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

**F5. Discoverable admin panel.** Hiding the admin URL is not security. Check: request `/admin`, `/dashboard`, and every admin API route logged out and as a normal user; the **server** must answer 401/403 (a client-side redirect does not count). Search the bundle for admin route names.
