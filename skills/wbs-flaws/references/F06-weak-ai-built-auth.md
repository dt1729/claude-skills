# F6. Weak AI-built auth

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

**F6. Weak AI-built auth.** Generated logins have allowed admin access in seconds and stored plain-text passwords. Check: passwords hashed (argon2/bcrypt) or delegated to an auth provider; role read from the server session, never from request body, client-settable JWT claims, or localStorage; sessions expire; reset tokens are single-use. Prefer a maintained auth library over generated auth code.
