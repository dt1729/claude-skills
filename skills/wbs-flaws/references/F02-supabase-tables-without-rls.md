# F2. Supabase tables without Row Level Security

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

**F2. Supabase tables without Row Level Security.** Tables made in the dashboard Table Editor get RLS on; tables made by SQL, migrations, or an AI agent do not. A publishable (anon) key in frontend code is by design; the breach is the missing policy behind it.
- Check: `select tablename from pg_tables where schemaname='public' and not rowsecurity;` must return nothing. `select tablename, policyname from pg_policies where qual='true' or with_check='true';` lists wide-open policies. Then, logged out: `curl "$SUPABASE_URL/rest/v1/<table>?select=*&limit=1" -H "apikey: $PUBLISHABLE_KEY"` must return `[]` or a permission error.
- Fix: `alter table … enable row level security;` plus per-user policies (`auth.uid() = user_id`); the secret/service key stays server-side. Explicit grants on new `public` tables reduce exposure but do not replace policies.
- Examples: Moltbook (Feb 2026): no RLS → 1.5M API tokens, 35,000 emails and private messages readable and writable. CVE-2025-48757: 170 of 1,645 scanned Lovable apps exposed data.
