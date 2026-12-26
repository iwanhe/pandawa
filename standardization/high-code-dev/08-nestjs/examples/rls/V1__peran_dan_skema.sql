-- NST-412: akun migrasi (pemilik tabel) terpisah dari akun aplikasi.
-- Akun dibuat DBA, password dari secret store:
--   create role app_migrasi login nosuperuser nobypassrls;
--   create role app_runtime login nosuperuser nobypassrls;
-- Berkas ini dijalankan Flyway sebagai app_migrasi.

create table permintaan (
   permintaan_id  uuid primary key default gen_random_uuid()
 , tenant_id      uuid           not null
 , nomor          varchar(30)    not null
 , total          numeric(18, 2) not null
 , constraint permintaan_nomor_uk unique (tenant_id, nomor)
 , constraint permintaan_tenant_uk unique (permintaan_id, tenant_id)
);

-- NST-415: foreign key memuat tenant_id. Pemeriksaan foreign key tidak tunduk pada RLS,
-- jadi tanpa tenant_id sebuah tenant bisa menempelkan baris ke permintaan tenant lain.
create table permintaan_baris (
   baris_id       bigint generated always as identity primary key
 , permintaan_id  uuid           not null
 , tenant_id      uuid           not null
 , nama           varchar(200)   not null
 , jumlah         numeric(18, 3) not null check (jumlah > 0)
 , constraint permintaan_baris_fk foreign key (permintaan_id, tenant_id)
      references permintaan (permintaan_id, tenant_id) on delete cascade
);
create index permintaan_baris_n1 on permintaan_baris (permintaan_id, tenant_id);

-- NST-413: setiap tabel berisi data tenant punya policy sendiri, termasuk tabel anak.
-- Konteks kosong menghasilkan null, sehingga tidak ada baris yang cocok.
alter table permintaan       enable row level security;
alter table permintaan       force  row level security;
alter table permintaan_baris enable row level security;
alter table permintaan_baris force  row level security;

create policy per_tenant on permintaan
   using      (tenant_id = nullif(current_setting('app.tenant_id', true), '')::uuid)
   with check (tenant_id = nullif(current_setting('app.tenant_id', true), '')::uuid);

create policy per_tenant on permintaan_baris
   using      (tenant_id = nullif(current_setting('app.tenant_id', true), '')::uuid)
   with check (tenant_id = nullif(current_setting('app.tenant_id', true), '')::uuid);

grant select, insert, update, delete on permintaan, permintaan_baris to app_runtime;
