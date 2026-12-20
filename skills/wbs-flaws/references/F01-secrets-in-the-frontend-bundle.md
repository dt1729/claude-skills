# F1. Secrets in the frontend bundle

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

**F1. Secrets in the frontend bundle.** Any `VITE_*` or `NEXT_PUBLIC_*` variable is compiled into JavaScript that every browser downloads.
- Check: `grep -rnE "(VITE_|NEXT_PUBLIC_)\w*(SECRET|PRIVATE|SERVICE|TOKEN|PASSWORD)" .env* src app` then build and scan the output: `grep -rEo "sk_live_[A-Za-z0-9]+|sb_secret_[A-Za-z0-9_-]+|service_role|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}" dist .next/static`.
- Fix: move the call behind a server route; rotate any key that ever shipped.
- Examples: an AI agent put a Stripe secret key in client code and 175 customers were charged $500 each before the key was rotated; an AI key visible in the browser console produced a $2,000 bill.
