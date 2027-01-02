# Changelog — Standar NestJS

Format mengikuti [Keep a Changelog](https://keepachangelog.com/id-ID/1.1.0/). Versi mengikuti aturan di [README utama](../README.md#11-siklus-hidup-dan-versi).

## [Belum dirilis]

## [0.3.0] - 2026-12-26

### Ditambahkan
- Aturan NST-411 (whitelist kolom dinamis), NST-412 (akun migrasi dan aplikasi terpisah, wajib untuk aplikasi baru), NST-413 s.d. NST-415 (Row Level Security, konteks per transaksi, foreign key gabungan), dan NST-609 (tenant hanya dari token). Total 63 aturan.
- `examples/rls`: migrasi contoh, serta `cek-akun.sql` dan `cek-rls.sql` sebagai gate CI.
- Endpoint daftar supplier menerima `urut` dari whitelist, dengan uji e2e.

### Diubah
- ESLint: pemeriksaan NST-402 mencakup `addOrderBy`, `groupBy`, `addGroupBy`, `distinctOn`, dan join; pemeriksaan baru untuk NST-411.
- TypeORM contoh dari 1.1.2 ke 1.1.4, dan `cross-spawn` (dev) dinaikkan karena celah kritis di Windows.
- Urutan bawaan daftar supplier menjadi yang terbaru lebih dulu.

## [0.2.0] - 2026-11-12

### Ditambahkan
- `Standar_NestJS.xlsx` dengan 57 aturan (NST-1xx s.d. NST-9xx) untuk NestJS 12.
- Konfigurasi `eslint.config.js` (standar 02 + aturan NestJS: forwardRef, barrel, SQL berparameter, process.env, console).
- API contoh `examples/benar-app` (guard OIDC, validasi Zod, model error, transaksi + outbox + Idempotency-Key, health, log JSON, Dockerfile) dengan 16 test termasuk e2e terhadap PostgreSQL.
- Contoh salah `examples/salah` yang memuat pelanggaran temuan spike.
- Checklist review dipetakan ke ID aturan.

### Diubah
- Status dari Evaluasi menjadi Draft.

## [0.1.0] - 2026-11-01

### Ditambahkan
- Kerangka folder: README, checklist review, folder contoh, dan changelog.
