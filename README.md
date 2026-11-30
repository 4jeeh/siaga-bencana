<div align="center">

<img src="mobile/branding/siaga_icon.svg" width="88" alt="Logo Siaga Bencana" />

<h1>Siaga Bencana</h1>

<p>
  Aplikasi mobile pemantauan bencana resmi BMKG, Radar Radius prioritas gempa, peta interaktif, dan pelaporan warga berjejak audit.<br />
  Proyek UAS Pemrograman Aplikasi Bergerak (Semester 5) oleh <strong>Jiddan Ibnu Ali</strong> (<code>24051214203</code>).
</p>

<p>
  <a href="https://github.com/4jeeh/siaga-bencana/releases/tag/v1.0.0"><img src="https://img.shields.io/badge/Release-v1.0.0-0F4C5C?style=for-the-badge&logo=github" alt="Release v1.0.0" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-15803D?style=for-the-badge" alt="License MIT" /></a>
  <a href="https://siaga-api-production.up.railway.app/docs"><img src="https://img.shields.io/badge/Live_API-Railway_HTTPS-0B0D0E?style=for-the-badge&logo=railway&logoColor=white" alt="Live API on Railway" /></a>
  <a href="docs/SECURITY_AUDIT.md"><img src="https://img.shields.io/badge/Database-Supabase_PostgreSQL-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase PostgreSQL" /></a>
</p>

<p>
  <a href="docs/QA_VERIFICATION.md"><img src="https://img.shields.io/badge/pytest-542_passed-16A34A?style=flat-square&logo=pytest&logoColor=white" alt="pytest 542 passed" /></a>
  <a href="docs/QA_VERIFICATION.md"><img src="https://img.shields.io/badge/flutter_test-118_passed-02569B?style=flat-square&logo=flutter&logoColor=white" alt="flutter_test 118 passed" /></a>
  <a href="docs/QA_VERIFICATION.md"><img src="https://img.shields.io/badge/APK_arm64-20.5_MB-0F4C5C?style=flat-square&logo=android&logoColor=white" alt="APK arm64 20.5 MB" /></a>
  <a href="docs/SECURITY_AUDIT.md"><img src="https://img.shields.io/badge/Supabase_Advisors-0_security_issues-15803D?style=flat-square" alt="Supabase Advisors 0 security issues" /></a>
</p>

<p>
  <a href="#fitur-utama">Fitur</a> &middot;
  <a href="#tech-stack">Tech Stack</a> &middot;
  <a href="#pratinjau-desain-ui">Pratinjau UI</a> &middot;
  <a href="#arsitektur-sistem">Arsitektur</a> &middot;
  <a href="#ringkasan-endpoint-api">API</a> &middot;
  <a href="#menjalankan-secara-lokal">Instalasi</a> &middot;
  <a href="#pengujian-qa-dan-keamanan">QA &amp; Keamanan</a> &middot;
  <a href="#lisensi">Lisensi</a>
</p>

</div>

Siaga Bencana menyatukan data resmi BMKG (gempa bumi serta potensi tsunami TEWS dan peringatan cuaca ekstrem Nowcast CAP 1.2) dengan laporan kondisi lapangan dari warga yang dimoderasi langsung oleh admin di dalam aplikasi yang sama. Seluruh kalkulasi spasial, scoring prioritas, validasi unggahan foto, dan pengelolaan notifikasi real-time diproses di backend REST API FastAPI di atas PostgreSQL relasional.

## Fitur Utama

Aplikasi memisahkan beban kerja secara tegas: klien mobile menjaga antarmuka tetap ringan, sementara server backend menampung sinkronisasi Open Data BMKG, kalkulasi geometri Haversine dan poligon CAP, moderasi transaksional, serta stream notifikasi.

1. **Sinkronisasi Terpusat BMKG TEWS dan Nowcast CAP 1.2:** Worker terjadwal di backend menarik pembaruan dari tiga endpoint DataMKG TEWS serta RSS CAP 1.2 setiap 300 detik dengan fenced lease database, proteksi SSRF/XML bomb, dan deteksi kedaluwarsa serta pembatalan (`Update`/`Cancel`).
2. **Radar Radius Gempa (`S = 60P + 25M + 15T`):** Server menghitung jarak episentrum ke zona pantau pengguna (`25`, `50`, atau `100 km`) memakai rumus Haversine di bumi penuh termasuk lintasan antimeridian, lalu menyusun skor prioritas informasi beserta penjelasan per komponen. Skor ini berfungsi sebagai pengurutan informasi, bukan prediksi ilmiah maupun pengganti peringatan resmi BMKG.
3. **Peta Interaktif dan Cuaca Zona:** Peta OpenStreetMap (`flutter_map`) menampilkan lingkaran radius pantau, marker gempa/cuaca ekstrem/laporan warga terverifikasi dengan batas 100 marker per permintaan, serta kartu ringkasan cuaca terkini dari Open-Meteo.
4. **Laporan Warga Berjejak Audit dan Moderasi Admin:** Warga mengirim laporan untuk lima kategori (`Gempa`, `Banjir`, `Erupsi`, `Cuaca Ekstrem`, dan `Kabut Asap/Lainnya`) dengan kompresi JPEG di klien hingga `1024 px` dan sanitasi EXIF Pillow di server. Admin dapat mengklaim dan memutuskan laporan lewat tab `Tinjau` secara atomik dengan pencatatan audit append-only serta penolakan otomatis terhadap self-review.
5. **Notifikasi Real-Time SSE dengan Fallback Hemat Baterai:** Kanal Server-Sent Events (`StreamingResponse`) memakai cursor sekuensial per akun dengan replay otomatis dan beralih ke smart polling ketika stream terputus, lalu berhenti saat aplikasi berada di latar belakang.

| Layar | Kode | Fungsi Utama |
|---|---|---|
| Akun & Setup Zona | `UI-01` | Registrasi, login JWT `HS256` (`flutter_secure_storage`), pencarian lokasi Nominatim/lokal, dan pengaturan radius `25/50/100 km` |
| Beranda & Feed | `UI-02` | Hero card status zona + cuaca Open-Meteo, filter `Sekitar`/`Semua`, dan urutan terbaru atau prioritas radar |
| Peta Interaktif | `UI-03` | Peta OpenStreetMap dengan lingkaran radius, filter kategori, pemilih titik zona/laporan manual, dan sheet detail |
| Lapor Warga & Tinjau | `UI-04` | Tab `Sekitar`, `Saya`, serta tab `Tinjau` khusus admin, form upload foto JPEG, dan riwayat verifikasi |
| Profil & Notifikasi | `UI-05` | Status koneksi real-time SSE, kontrol izin notifikasi lokal, ubah zona pantau, dan daftar notifikasi terbaca/belum |
| Detail Bencana | `UI-06` | Atribut gempa/tsunami/shakemap atau poligon cuaca ekstrem CAP, rincian skor radar `60P+25M+15T`, dan laporan terkait |

## Tech Stack

<p>
  <img src="https://img.shields.io/badge/Flutter-3.47.7-02569B?style=for-the-badge&logo=flutter&logoColor=white" alt="Flutter 3.47.7" />
  <img src="https://img.shields.io/badge/Dart-3.13.5-0175C2?style=for-the-badge&logo=dart&logoColor=white" alt="Dart 3.13.5" />
  <img src="https://img.shields.io/badge/Python-3.15.0-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.15.0" />
  <img src="https://img.shields.io/badge/FastAPI-0.163.0-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI 0.163.0" />
  <img src="https://img.shields.io/badge/PostgreSQL-15%2B-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL 15+" />
  <img src="https://img.shields.io/badge/Supabase-Storage_%26_DB-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase" />
  <img src="https://img.shields.io/badge/Railway-Production_Host-0B0D0E?style=for-the-badge&logo=railway&logoColor=white" alt="Railway" />
  <img src="https://img.shields.io/badge/Docker-Non--Root_Image-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/OpenStreetMap-Maps_%26_Search-7EBC6F?style=for-the-badge&logo=openstreetmap&logoColor=white" alt="OpenStreetMap" />
</p>

| Lapisan | Teknologi & Pustaka Utama |
|---|---|
| Aplikasi Mobile (`mobile/`) | Flutter `3.47.7`, Dart `3.13.5`, `provider` `6.1.5+1` (MVVM), `go_router` `14.8.1`, `http` `1.6.0`, `flutter_map` `8.3.2`, `latlong2` `0.10.1`, `geolocator` `14.1.2`, `image_picker` `1.2.4`, `image` `4.13.1`, `flutter_local_notifications` `23.0.3`, `flutter_secure_storage` `11.2.0` |
| Backend REST API (`backend/`) | Python `3.15.0`, FastAPI `0.163.0`, Uvicorn `0.54.0`, SQLModel `0.0.50`, SQLAlchemy `2.1.8`, Pydantic `2.14.3`, `psycopg[binary]` `3.3.9`, `httpx` `0.28.1`, `python-multipart` `0.0.34`, Pillow `13.0.0`, `pwdlib[argon2]` `0.4.2`, PyJWT `2.15.1` |
| Database & Storage | PostgreSQL 15+ di Supabase (`ap-southeast-1`, schema non-publik `siaga`, 12 tabel bisnis, 13 foreign key `RESTRICT`, 3 trigger audit) dan Supabase Storage privat (`citizen-reports`) |
| Hosting & Fallback | Railway (`Dockerfile` non-root Python 3.15, Supavisor Session Pooler TLS, proxy CIDR allowlist) dengan dukungan penuh dijalankan pada `localhost` dan mode `SIMULASI` offline |
| Sumber Data Terbuka | Open Data BMKG (TEWS JSON & Nowcast CAP 1.2 XML), OpenStreetMap (tile peta & geocoding Nominatim), dan Open-Meteo (cuaca terkini) |

## Pratinjau Desain UI

<p align="center">
  <img src="docs/wireframes/png/overview-hifi.png" alt="Overview Hi-Fi Wireframe Siaga Bencana" width="100%" />
</p>

Dokumentasi rancangan seluruh enam layar, matriks state (`loading`, `empty`, `offline`, `degraded`, `stale`, `409`, `SIMULASI`), dan standar aksesibilitas tersedia di [docs/UI_SPEC.md](docs/UI_SPEC.md) serta file desain [docs/wireframes/siaga-bencana-v1.figcraft](docs/wireframes/siaga-bencana-v1.figcraft).

## Arsitektur Sistem

Aplikasi mobile hanya berkomunikasi dengan backend REST API FastAPI melalui HTTPS JSON dan stream SSE. Klien Flutter tidak pernah mengakses database PostgreSQL atau kredensial Storage Supabase secara langsung.

```mermaid
flowchart LR
  App["Flutter Mobile App<br/>(Provider MVVM, OSM, SSE Client)"] -->|HTTPS JSON + SSE /api/v1| Api["FastAPI Backend<br/>(Railway / Localhost)"]
  Api -->|BMKG TEWS & Nowcast CAP 1.2| Bmkg["Open Data BMKG"]
  Api -->|Geocoding & Cuaca| Ext["Nominatim OSM & Open-Meteo"]
  Api -->|psycopg TLS role siaga_runtime| Db[("Supabase PostgreSQL<br/>schema siaga")]
  Api -->|Upload & Signed URL 300s| Bucket[("Supabase Storage<br/>bucket privat")]
  App -->|Tile PNG| Osm["OpenStreetMap Tiles"]
```

## Ringkasan Endpoint API

Layanan live tersedia di `https://siaga-api-production.up.railway.app` dengan dokumentasi Swagger interaktif di [Swagger UI (`/docs`)](https://siaga-api-production.up.railway.app/docs). Skema lengkap DTO, validasi, dan kode error terdokumentasi di [docs/API_CONTRACT.md](docs/API_CONTRACT.md).

| Kelompok | Endpoint (`/api/v1`) | Keterangan Singkat |
|---|---|---|
| Autentikasi | `POST /auth/register`, `POST /auth/login`, `GET /me` | Registrasi (`citizen`), login JWT `HS256`, baca profil aktif langsung dari database |
| Zona, Lokasi & Cuaca | `GET/PUT /me/zone`, `GET /locations/search`, `GET /me/weather` | Pengaturan radius `25/50/100 km`, pencarian kota Nominatim/lokal, cuaca Open-Meteo |
| Bencana & Peta | `GET /events`, `GET /events/{event_id}`, `GET /map/markers` | Feed resmi terurut waktu/prioritas radar, detail lengkap + poligon, maksimal 100 marker peta |
| Laporan Warga & Media | `POST/GET /reports`, `GET /reports/{report_id}`, `GET /reports/{report_id}/photo-url` | Unggah multipart idempoten, daftar `nearby`/`mine`/`review`/`verified`, URL baca foto 300 detik |
| Moderasi Admin | `POST /reports/{report_id}/claim`, `POST /reports/{report_id}/decision`, `GET /reports/{report_id}/verifications` | Klaim & keputusan `verified`/`rejected` berdasar `expected_version` (`409` bila bentrok) dan log audit |
| Notifikasi & Stream | `GET /me/notifications`, `POST /me/notifications/{id}/read`, `GET /me/notifications/sync`, `GET /me/notifications/stream` | Riwayat notifikasi, mark-read, catch-up cursor, dan stream SSE real-time |
| Operasional | `GET /health`, `GET /ready` | Liveness mode aplikasi dan readiness pengecekan role DB, migrasi `0001_foundation`, serta Storage |

## Menjalankan Secara Lokal

Prasyarat sistem: Python `3.15.0`, PostgreSQL `15+`, Flutter SDK `3.47.7`, dan Git.

1. Siapkan database PostgreSQL lokal (`127.0.0.1:54329`), buat role/konfigurasi `.env`, dan nyalakan API backend dari direktori `backend/`:

```powershell
.venv\Scripts\python.exe scripts\local_pg.py start
.venv\Scripts\python.exe scripts\bootstrap_local.py
.venv\Scripts\python.exe scripts\configure_local.py
.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000 --workers 1 --no-proxy-headers
```

Apabila `pg_ctl start` diblokir sandbox Windows, jalankan `.venv\Scripts\python.exe scripts\local_pg.py foreground` pada jendela terminal terpisah. Pendaftaran lewat `/api/v1/auth/register` selalu membuat akun `citizen` tanpa akun admin hardcoded di kode sumber; untuk menguji tab `Tinjau` admin, promosikan satu akun menjadi `'admin'` lewat SQL owner pada PostgreSQL lokal atau Supabase SQL Editor. Untuk mode offline tanpa internet (`SIMULASI`), jalankan dengan `APP_MODE=simulation`, `BMKG_SYNC_ENABLED=false`, database berakhiran `_simulation`, dan `SIMULATION_CLOCK` UTC.

2. Jalankan aplikasi Flutter dari direktori `mobile/` menuju API lokal (aktifkan `adb reverse tcp:8000 tcp:8000` untuk perangkat Android via USB, atau biarkan `10.0.2.2` di emulator):

```powershell
flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000/api/v1
```

3. Bangun APK release siap pasang per arsitektur CPU yang langsung terhubung ke server produksi Railway HTTPS:

```powershell
flutter build apk --release --split-per-abi --dart-define=API_BASE_URL=https://siaga-api-production.up.railway.app/api/v1
```

## Pengujian, QA, dan Keamanan

Seluruh suite otomatis dijalankan setelah perubahan kode terakhir dan dicatat beserta pengukuran `NFR-01..10`, `AC-01..24`, serta audit OWASP/MASVS di [docs/QA_VERIFICATION.md](docs/QA_VERIFICATION.md) dan [docs/SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md).

| Pemeriksaan | Perintah | Hasil Terobservasi (`v1.0.0`) |
|---|---|---|
| Lint Backend | `backend\.venv\Scripts\python.exe -m ruff check backend scripts` | Lolos (`All checks passed!`) |
| Test Backend & PostgreSQL | `backend\.venv\Scripts\python.exe -m pytest backend/tests -q` | `542 passed` pada PostgreSQL terisolasi |
| Live Smoke E2E | `backend\.venv\Scripts\python.exe backend/scripts/smoke_live.py` | `1 passed` (Flutter HTTP ke Uvicorn dan PostgreSQL) |
| Analisis Statis Mobile | `cd mobile && flutter analyze` | Lolos (`No issues found!`) |
| Unit, Widget & A11y Mobile | `cd mobile && flutter test` | `118 passed` (termasuk `meetsGuideline` kontras dan tap target) |
| Release Split APK | `flutter build apk --release --split-per-abi` | Berhasil (`app-arm64-v8a-release.apk` `20.5 MB` terverifikasi di Android 13) |
| Cloud Supabase & Railway | `get_advisors` & smoke HTTPS produksi `v1.0.0` | `0` security/health lint Supabase; `/health`, `/ready`, `/openapi.json` (`1.0.0`), SSE, Storage URL 300s lulus |

## Struktur Repository dan Dokumentasi

```text
Siaga Bencana/
├── backend/            # FastAPI REST API, worker BMKG, SQLModel, scripts lokal & 542 pytest
├── mobile/             # Aplikasi Flutter MVVM (6 layar), branding SVG & 118 unit/widget test
├── docs/               # Perencanaan terkunci, ERD SQL, kontrak API, wireframe FigCraft, laporan QA & keamanan
├── Dockerfile          # Image produksi non-root Python 3.15 dengan allowlist proxy CIDR Railway
├── .dockerignore       # Pembatasan context build Docker (bebas .env/cache/mobile)
├── LICENSE             # Lisensi MIT
└── README.md
```

Seluruh berkas acuan di direktori `docs/` terindeks pada [docs/README.md](docs/README.md):

| Dokumen | Isi Utama |
|---|---|
| [docs/IDEA.md](docs/IDEA.md) & [docs/PRD.md](docs/PRD.md) | Konsep produk, ruang lingkup, 24 acceptance criteria, dan target non-fungsional |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) & [docs/ERD.sql](docs/ERD.sql) | Diagram alur sistem, DDL PostgreSQL 15+ schema `siaga`, indeks, dan trigger audit |
| [docs/API_CONTRACT.md](docs/API_CONTRACT.md) & [docs/UI_SPEC.md](docs/UI_SPEC.md) | Spesifikasi REST `/api/v1`, SSE replay, serta rancangan layar Material 3 + aksesibilitas |
| [docs/QA_VERIFICATION.md](docs/QA_VERIFICATION.md) & [docs/SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md) | Laporan lengkap QA/NFR/a11y serta audit keamanan OWASP, PostgreSQL, dan deploy live |
| [docs/SCHEDULE.md](docs/SCHEDULE.md), [docs/HANDOFF.md](docs/HANDOFF.md), [docs/SLICE1_VERIFICATION.md](docs/SLICE1_VERIFICATION.md) | Catatan jadwal Hari 1 sampai rilis `v1.0.0` dan bukti verifikasi lintas fase |

## Sumber Data, Atribusi, dan Lisensi

Data gempa bumi, potensi tsunami, shakemap, serta peringatan dini cuaca ekstrem bersumber dari Open Data BMKG (`data.bmkg.go.id` dan `bmkg.go.id`). Peta dasar dan pencarian alamat memanfaatkan layanan terbuka [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors serta geocoding Nominatim, sedangkan informasi cuaca lokal pada Beranda berasal dari API terbuka [Open-Meteo](https://open-meteo.com/).

Perangkat lunak dalam repository ini dirilis di bawah lisensi MIT; lihat berkas [`LICENSE`](LICENSE) untuk ketentuan lengkap.
