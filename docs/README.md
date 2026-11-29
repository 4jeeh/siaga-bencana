# Dokumentasi Proyek Siaga Bencana (`v1.0.0`)

Seluruh dokumen di direktori ini menjadi rujukan resmi desain, kontrak API, skema database, jadwal, verifikasi QA, dan audit keamanan proyek. Nama objek database mengikuti [ERD.sql](ERD.sql), kontrak endpoint dan DTO mengikuti [API_CONTRACT.md](API_CONTRACT.md), dan rancangan layar mengikuti [UI_SPEC.md](UI_SPEC.md).

1. [IDEA.md](IDEA.md) : Konsep awal dan dua pembeda utama (Radar Radius dan laporan warga berjejak verifikasi).
2. [PRD.md](PRD.md) : Ruang lingkup produk, aturan bisnis, 24 acceptance criteria (`AC-01..24`), dan target NFR (`NFR-01..10`).
3. [ARCHITECTURE.md](ARCHITECTURE.md) : Lapisan layanan, diagram alur Mermaid, leasing worker BMKG, idempotensi, dan fallback lokal.
4. [ERD.sql](ERD.sql) : DDL PostgreSQL 15+ schema `siaga` dengan 12 tabel, 13 foreign key `RESTRICT`, indeks, dan tiga trigger pengawal.
5. [API_CONTRACT.md](API_CONTRACT.md) : Spesifikasi REST `/api/v1` lengkap beserta format error, upload foto JPEG, dan replay SSE.
6. [UI_SPEC.md](UI_SPEC.md) : Enam layar Material 3, wiring ViewModel, matriks state, dan aksesibilitas, dilengkapi [siaga-bencana-v1.figcraft](wireframes/siaga-bencana-v1.figcraft) ([overview.png](wireframes/png/overview.png) dan [overview-hifi.png](wireframes/png/overview-hifi.png)).
7. [SLICE1_VERIFICATION.md](SLICE1_VERIFICATION.md) : Catatan verifikasi awal fondasi, auth, dan migrasi.
8. [QA_VERIFICATION.md](QA_VERIFICATION.md) : Hasil uji QA otomatis, audit aksesibilitas, pengukuran NFR, uji fisik perangkat Android, dan penyelarasan materi kuliah.
9. [SECURITY_AUDIT.md](SECURITY_AUDIT.md) : Audit keamanan OWASP API/MASVS, hardening kode serta Dockerfile, review PostgreSQL, deploy live Railway + Supabase, dan verifikasi fallback.
10. [SCHEDULE.md](SCHEDULE.md) : Rekap jadwal pengerjaan Harian Hari 1 hingga Hari 13 (`v1.0.0`) serta agenda deliverables UAS pasca-rilis.
11. [HANDOFF.md](HANDOFF.md) : Ringkasan keputusan terkunci dan status akhir lintas fase.
