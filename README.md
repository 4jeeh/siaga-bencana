# Siaga Bencana (`v1.0.0`)

Siaga Bencana adalah aplikasi pemantauan bencana berbasis Flutter dan REST API FastAPI dengan database relasional PostgreSQL. Proyek ini disusun oleh Jiddan Ibnu Ali (`24051214203`) untuk Tugas Besar / UAS mata kuliah Pemrograman Aplikasi Bergerak (Semester 5).

Aplikasi menyinkronkan data gempa bumi serta potensi tsunami dari BMKG TEWS dan peringatan cuaca ekstrem dari BMKG Nowcast CAP 1.2 melalui backend, menghitung kedekatan terhadap zona pantau pengguna di server, menyediakan peta interaktif OpenStreetMap, menerima laporan kondisi lapangan dari warga beserta moderasi admin di aplikasi, dan menyalurkan notifikasi real-time melalui Server-Sent Events (SSE).

## Fitur Utama

Backend menarik pembaruan resmi dari tiga endpoint JSON DataMKG TEWS serta feed RSS CAP 1.2 BMKG secara berkala dan menyimpannya di PostgreSQL agar permintaan klien selalu cepat dan tidak langsung menembak sumber BMKG. Untuk gempa bumi, Radar Radius menghitung skor prioritas informasi `S = 60P + 25M + 15T` berdasarkan jarak ke zona pantau (`25`, `50`, atau `100 km`), magnitudo, dan kebaruan kejadian. Untuk peringatan cuaca ekstrem CAP, kecocokan dihitung dari poligon area aktif serta status siklus peringatan (`Alert`, `Update`, `Cancel`, kedaluwarsa). Skor radar bersifat panduan prioritas informasi, bukan prediksi ilmiah maupun pengganti peringatan resmi; kejadian di luar radius tetap bisa dilihat pada mode semua kejadian.

Di sisi pengguna, aplikasi memiliki lima layar utama ditambah halaman detail kejadian: layar Akun serta pengaturan zona (GPS satu kali atau pemilih manual peta plus pencarian lokasi), Beranda dengan ringkasan kondisi zona dan cuaca terkini Open-Meteo, Peta Interaktif OpenStreetMap dengan lingkaran radius dan batas maksimal 100 marker, Lapor Warga untuk lima kategori (`Gempa`, `Banjir`, `Erupsi`, `Cuaca Ekstrem`, dan `Kabut Asap/Lainnya`) lengkap dengan unggah foto JPEG terkompresi dan tab `Tinjau` khusus role admin, serta layar Profil yang menampilkan riwayat notifikasi dan status kanal real-time. Notifikasi menggunakan SSE (`StreamingResponse`) yang otomatis beralih ke smart polling ketika stream terputus serta berhenti saat aplikasi berada di latar belakang.

## Arsitektur & Stack Teknologi

Seluruh akses bisnis aplikasi mobile melewati REST API FastAPI (`/api/v1`) dengan autentikasi token JWT `HS256` dan hashing Argon2id; aplikasi Flutter tidak berhubungan langsung dengan tabel PostgreSQL maupun kunci rahasia Supabase.

```text
Flutter Mobile App (mobile/)
        |  HTTPS REST JSON & SSE (/api/v1)
        v
FastAPI REST API (backend/ - Railway HTTPS / Localhost)
   |-- Sinkronisasi terjadwal BMKG TEWS & Nowcast CAP 1.2
   |-- Kalkulasi Haversine, antimeridian, poligon CAP & skor radar
   |-- Validasi upload JPEG (Pillow), moderasi atomik & stream SSE
        |  SQLModel / SQLAlchemy (psycopg, role least-privilege)
        v
PostgreSQL Relasional schema `siaga` + Storage privat (Supabase / PostgreSQL lokal)
```

Klien mobile dibangun memakai Flutter `3.47.7` dan Dart `3.13.5` dengan pola MVVM menggunakan `provider` (`ChangeNotifier`), `go_router`, `http`, `flutter_map` (OpenStreetMap), `geolocator`, `image_picker` dan `image`, `flutter_local_notifications`, serta `flutter_secure_storage`. Backend memakai Python `3.15.0`, FastAPI `0.163.0`, Uvicorn `0.54.0`, SQLModel, SQLAlchemy, Pydantic v2, `psycopg[binary]`, `httpx`, `Pillow`, `pwdlib[argon2]`, dan `PyJWT`. Data relasional terdiri dari 12 tabel utama pada schema non-publik `siaga` dengan 13 foreign key `ON DELETE RESTRICT`, constraint batas numerik serta koordinat bumi, dan tiga trigger pengawal transisi laporan serta jejak audit append-only.

## Lingkungan Live & Fallback Lokal

Layanan API produksi berjalan di `https://siaga-api-production.up.railway.app` (dokumentasi interaktif di `/docs`, health check di `/api/v1/health`, dan readiness check di `/api/v1/ready`) yang terhubung ke PostgreSQL serta bucket Storage privat `citizen-reports` di Supabase region Singapura (`ap-southeast-1`). Apabila diperlukan saat demo tanpa internet atau ketika kuota hosting terbatas, seluruh stack dapat dijalankan penuh di `localhost` maupun dalam mode `SIMULASI` offline tanpa mengubah kode.

## Menjalankan Secara Lokal (PowerShell)

Siapkan PostgreSQL lokal di `127.0.0.1:54329` dan environment backend dari folder `backend/`:

```powershell
.venv\Scripts\python.exe scripts\local_pg.py start
.venv\Scripts\python.exe scripts\bootstrap_local.py
.venv\Scripts\python.exe scripts\configure_local.py
.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000 --workers 1 --no-proxy-headers
```

Jika `pg_ctl start` terhalang izin sandbox Windows, jalankan `.venv\Scripts\python.exe scripts\local_pg.py foreground` pada terminal terpisah. Daftar akun melalui aplikasi atau `/docs` (`POST /api/v1/auth/register`) selalu menghasilkan role `citizen`. Tidak ada akun admin bawaan di source code; untuk mengaktifkan tab `Tinjau` admin pada satu akun demo, promosikan kolom `role` menjadi `'admin'` melalui SQL owner (`MIGRATION_DATABASE_URL` lokal atau SQL Editor Supabase).

Untuk menjalankan aplikasi Flutter di `mobile/` terhadap backend lokal (pastikan `adb reverse tcp:8000 tcp:8000` aktif bila memakai HP fisik via USB, atau biarkan `10.0.2.2` di emulator):

```powershell
flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Untuk membangun APK release per arsitektur yang terhubung langsung ke server produksi Railway HTTPS:

```powershell
flutter build apk --release --split-per-abi --dart-define=API_BASE_URL=https://siaga-api-production.up.railway.app/api/v1
```

## Pengujian & Verifikasi

```powershell
backend\.venv\Scripts\python.exe -m ruff check backend scripts
backend\.venv\Scripts\python.exe -m pytest backend/tests -q
backend\.venv\Scripts\python.exe backend/scripts/smoke_live.py
cd mobile; flutter analyze; flutter test
```

## Struktur Repository & Dokumentasi

Direktori `backend/` berisi kode FastAPI (`app/`), skrip operasional serta PostgreSQL lokal (`scripts/`), dan suite uji (`tests/`). Direktori `mobile/` memuat kode sumber Flutter (`lib/`), unit/widget/smoke test (`test/`), dan konfigurasi Android ter-harden (`android/`). Seluruh dokumen perencanaan, kontrak, audit, dan verifikasi tersimpan di `docs/`:

1. [docs/IDEA.md](docs/IDEA.md) (konsep awal dan dua fitur pembeda)
2. [docs/PRD.md](docs/PRD.md) (ruang lingkup, kebutuhan fungsional, 24 acceptance criteria, dan target NFR)
3. [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (arsitektur sistem, diagram Mermaid, konkurensi, dan alur SSE)
4. [docs/ERD.sql](docs/ERD.sql) (DDL PostgreSQL 15+ schema `siaga` dengan 12 tabel, constraint, indeks, dan trigger audit)
5. [docs/API_CONTRACT.md](docs/API_CONTRACT.md) (kontrak REST `/api/v1`, skema DTO, idempotensi, dan replay cursor)
6. [docs/UI_SPEC.md](docs/UI_SPEC.md) serta [wireframes FigCraft](docs/wireframes/siaga-bencana-v1.figcraft) (spesifikasi enam layar Material 3 dan prototipe visual)
7. [docs/QA_VERIFICATION.md](docs/QA_VERIFICATION.md) (hasil uji QA, aksesibilitas, pengukuran NFR, dan pemetaan `AC-01..24`)
8. [docs/SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md) (hasil audit OWASP/MASVS, review PostgreSQL, deploy Railway, dan verifikasi Supabase)
9. [docs/SCHEDULE.md](docs/SCHEDULE.md), [docs/HANDOFF.md](docs/HANDOFF.md), dan [docs/SLICE1_VERIFICATION.md](docs/SLICE1_VERIFICATION.md) (catatan jadwal dan progres per fase)
