-- Gate CI untuk NST-412, berlaku untuk semua aplikasi. Jalankan sebagai akun aplikasi setelah migrasi:
--   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f cek-akun.sql
do $$
begin
   if exists (select from pg_roles where rolname = current_user and (rolsuper or rolbypassrls)) then
      raise exception 'NST-412: akun % adalah superuser atau punya BYPASSRLS', current_user;
   end if;

   if exists (select from pg_class
              where relnamespace = current_schema()::regnamespace
                and relkind in ('r', 'p') and pg_get_userbyid(relowner) = current_user) then
      raise exception 'NST-412: akun % adalah pemilik tabel; pakai akun aplikasi terpisah', current_user;
   end if;

   if has_schema_privilege(current_user, current_schema(), 'CREATE') then
      raise exception 'NST-412: akun % boleh membuat objek di skema %', current_user, current_schema();
   end if;
end $$;
