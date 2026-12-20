-- F2: Supabase Row Level Security. Run with the project's SQL editor or psql
-- against STAGING. Save the output to security/evidence/f2-rls.txt.

-- 1. Must return no rows: public tables without RLS.
select tablename from pg_tables where schemaname='public' and not rowsecurity;

-- 2. Wide-open policies: review every row returned.
select tablename, policyname from pg_policies where qual='true' or with_check='true';

-- 3. Then, logged out (run in a shell, not here):
--    curl "$SUPABASE_URL/rest/v1/<table>?select=*&limit=1" -H "apikey: $PUBLISHABLE_KEY"
--    must return [] or a permission error, for every exposed table.
