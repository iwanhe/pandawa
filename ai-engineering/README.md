# PANDAWA AI-Native Engineering

Program untuk meningkatkan PANDAWA dari repository Oracle development dan Claude skills menjadi engineering system lintas Oracle dan high-code, dengan Claude Code sebagai coding agent utama.

## Prinsip

- **Baseline first:** pertahankan aset aktif di `skills/`, standar Oracle, aplikasi, dokumentasi, dan pipeline yang telah ada.
- **Incremental:** perubahan kecil melalui branch dan pull request; jangan melakukan migrasi massal pada tahap fondasi.
- **Evidence-driven:** setiap skill dan agent harus punya sumber, pemilik, versi, evaluasi, dan bukti pengujian.
- **Human accountable:** AI membantu analisis dan implementasi; keputusan arsitektur, akses, deployment, dan perubahan produksi tetap pada manusia yang berwenang.
- **Vendor-aware:** Claude Code menjadi agent utama, tetapi format dan workflow dijaga agar tidak mengunci pengetahuan hanya pada satu vendor.
- **Secure by default:** least privilege, secret hygiene, data minimization, dependency review, auditability.

## Dokumen program

| Dokumen | Tujuan |
|---|---|
| [Baseline audit](BASELINE-AUDIT.md) | Kondisi repo yang diverifikasi dan gap |
| [Roadmap](ROADMAP.md) | Tahapan dan acceptance criteria |
| [External benchmark](EXTERNAL-BENCHMARK.md) | Referensi eksternal dan keputusan adopsi |
| [Skill registry](SKILL-REGISTRY.json) | Inventaris awal skill dan status review |

## Struktur target (evolusi, bukan migrasi paksa)

```text
.
├── CLAUDE.md
├── .claude/
│   └── agents/
│       ├── solution-architect.md
│       ├── oracle-engineer.md
│       ├── qa-engineer.md
│       └── security-reviewer.md
├── ai-engineering/
│   ├── README.md
│   ├── BASELINE-AUDIT.md
│   ├── ROADMAP.md
│   ├── EXTERNAL-BENCHMARK.md
│   └── SKILL-REGISTRY.json
├── skills/                  # existing PANDAWA library; retained
├── .github/workflows/       # staged validation and CI
└── existing Oracle apps, EBS customizations, standards and docs
```

## Cara kerja

1. Baca `CLAUDE.md` dan standar domain terkait.
2. Pilih skill aktif yang sesuai dari registry; cek provenance dan lisensi.
3. Gunakan agent spesialis untuk review independen.
4. Jalankan eval dan quality gates.
5. Ajukan perubahan lewat PR; tidak ada auto-deploy ke production.

## Status

Tahap awal ini menambahkan tata kelola dan panduan Claude Code. Ini belum berarti seluruh skills telah diaudit, seluruh agent telah dievaluasi, atau CI sudah menjalankan seluruh tes aplikasi Oracle. Status implementasi aktual dicatat di [Roadmap](ROADMAP.md).
