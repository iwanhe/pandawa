-- Gate CI untuk NST-413, berlaku bila database memuat data beberapa tenant. Jalankan setelah cek-akun.sql:
--   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f cek-rls.sql
-- Tabel yang memang tidak berisi data tenant didaftarkan di "dikecualikan", dengan alasan di PR.
do $$
declare
   dikecualikan constant text[] := array['flyway_schema_history'];
   l_tabel text;
begin
   select string_agg(c.relname, ', ' order by c.relname)
     into l_tabel
     from pg_class c
    where c.relnamespace = current_schema()::regnamespace
      and c.relkind in ('r', 'p')
      and c.relname <> all (dikecualikan)
      and not (c.relrowsecurity and c.relforcerowsecurity
               and exists (select from pg_policy p where p.polrelid = c.oid));
   if l_tabel is not null then
      raise exception 'NST-413: tabel tanpa RLS lengkap: %', l_tabel;
   end if;
end $$;
