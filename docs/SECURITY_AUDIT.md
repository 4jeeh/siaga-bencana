# Laporan Audit Keamanan — Siaga Bencana (Hari 12)

**Tanggal:** 29 November 2026  
**Author:** Jiddan Ibnu Ali (`24051214203`)  
**Status:** **Stage 1 & Stage 2 SELESAI** — hardening kode, audit PostgreSQL & OWASP, provisioning **Supabase Free (`ap-southeast-1`)**, deploy **Railway (`production_live`)**, verifikasi live HTTPS + private Storage + SSE, dan uji fallback `localhost` / `SIMULASI` lulus.

---

## 1. Cakupan & Metode Audit

- **Permukaan yang diaudit:** `backend/app/`, `backend/scripts/`, `backend/tests/`, `backend/requirements.txt`, `mobile/lib/`, `mobile/android/`, `mobile/pubspec.lock`, `docs/ERD.sql`, `Dockerfile`, `.dockerignore`, dan seluruh riwayat Git `origin/main`.
- **Catatan alat:** MCP `coderabbit_coderabbit` terhubung pada repo `4jeeh/siaga-bencana` (`posture: null`, `list_security_scans: []`), namun `get_credits` mengembalikan `prepaid: unavailable` dan `legacyCli: unavailable`, sehingga Deep Scan cloud CodeRabbit tidak memiliki kredit aktif. Audit penuh dilakukan langsung secara source-first terhadap batas kepercayaan (*trust boundary*) berikut checklist 4 materi keamanan dosen di [QA_VERIFICATION.md](QA_VERIFICATION.md#L101-L106).

---

## 2. Keterlusuran OWASP API Security Top 10 & Mobile OWASP MASVS

| Kontrol Keamanan | Implementasi Terverifikasi | Berkas Acuan |
|---|---|---|
| **AuthN, Hash & JWT** | Argon2id (`pwdlib` + equal-cost `DUMMY_HASH`), JWT `HS256` allowlist + klaim wajib `sub`/`iss`/`aud`/`iat`/`exp` (`exp > iat`), TTL terikat `3600–604800`s, status `role`/`active` dibaca ulang dari DB tiap request. | [security.py](../backend/app/core/security.py), [auth.py](../backend/app/services/auth.py), [routes.py](../backend/app/api/v1/routes.py) |
| **Otorisasi & BOLA/IDOR** | Isolasi `ReportPublic` vs `ReportPrivate`, penolakan 404 laporan non-`verified` bukan milik sendiri, moderator non-self + pemegang klaim + `expected_version` (`409`), ownership cursor `user_id` di sync/SSE (`409`), serta signed URL baca 300s tanpa JWT di query string SSE/media. | [reports.py](../backend/app/services/reports.py), [notifications.py](../backend/app/services/notifications.py), [storage.py](../backend/app/services/storage.py) |
| **Input, JSON & Upload Hardening** | Batas body `3 MiB`, penolak key JSON duplikat/`NaN`/`Infinity`, larangan parameter query tak dikenal/berulang, boundary multipart eksplisit, validasi magic byte JPEG + `Image.open` header (`<=4096px`/`<=16MP`) + re-encode `1024px` strip EXIF + `object_key` UUID tervalidasi & traversal guard. | [main.py](../backend/app/main.py), [routes.py](../backend/app/api/v1/routes.py), [media.py](../backend/app/services/media.py), [storage.py](../backend/app/services/storage.py) |
| **SSRF & XML Hardening (BMKG)** | Allowlist host HTTPS `data.bmkg.go.id`/`www.bmkg.go.id`/`bmkg.go.id`, pin alamat IP publik (`is_global`, bukan multicast/reserved) saat TLS SNI, batas 2 MiB + gzip bomb check, tolak `DOCTYPE`/`ENTITY` & encoding non-UTF-8, batas kedalaman XML `32`/node `50.000`/vertex `10.000`. | [bmkg_fetch.py](../backend/app/services/bmkg_fetch.py), [bmkg_parser.py](../backend/app/services/bmkg_parser.py) |
| **Penyimpanan & Transport Mobile** | Token sesi tersimpan di `flutter_secure_storage` (tanpa password), `ApiConfig.baseUrl` memaksa `HTTPS` saat `kReleaseMode`, path API relatif tervalidasi (`_uri`), `followRedirects = false`. | [session_store.dart](../mobile/lib/core/session/session_store.dart), [api_config.dart](../mobile/lib/core/config/api_config.dart), [api_client.dart](../mobile/lib/core/network/api_client.dart) |
| **Sanitasi Error & Log** | Handler error seragam tanpa stack trace/pesan SQL/DSN di response atau log `exception_type`; filter `redact_photo_query` menghapus query signature foto di log akses Uvicorn. | [errors.py](../backend/app/core/errors.py), [main.py](../backend/app/main.py) |

---

## 3. Temuan & Perbaikan Stage 1 (Hari 12)

| ID | Keparahan | Area | Masalah Sebelum Perbaikan & Solusi Terpasang |
|---|---|---|---|
| **SEC-01** | Medium | Mobile Android | [AndroidManifest.xml](../mobile/android/app/src/main/AndroidManifest.xml) belum menonaktifkan backup ADB/cloud maupun cleartext di build release. **Fix:** menambahkan `android:allowBackup="false"` dan `android:usesCleartextTraffic="false"` di `main`, serta `tools:replace="android:usesCleartextTraffic"` dengan `true` hanya di [debug](../mobile/android/app/src/debug/AndroidManifest.xml) & [profile](../mobile/android/app/src/profile/AndroidManifest.xml) untuk `localhost`/`10.0.2.2`. |
| **SEC-02** | Medium | Backend HTTP | Aplikasi FastAPI belum eksplisit `debug=False` dan baru mengirim `X-Request-ID` + `Cache-Control: no-store`. **Fix:** menyetel `debug=False` dan header global `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy: geolocation=(), camera=(), microphone=()`, serta `Strict-Transport-Security` khusus `app_mode == "production_live"` di [main.py](../backend/app/main.py). |
| **SEC-03** | High | Proxy & Deploy | Deployment Railway belum memiliki `Dockerfile`/`.dockerignore` terkunci; menjalankan Uvicorn tanpa `--proxy-headers` berisiko membuat seluruh user berbagi satu bucket `RateLimiter`, sedangkan mempercayai sembarang `X-Forwarded-For` membuka bypass spoofing. **Fix:** menambah [Dockerfile](../Dockerfile) (non-root `appuser`, `python:3.15-slim`, `--workers 1`, `--proxy-headers --forwarded-allow-ips=100.64.0.0/10,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,127.0.0.1,::1,fc00::/7`) dan [.dockerignore](../.dockerignore) allowlist. |
| **SEC-04** | Blocker Deploy | Supabase & Pooler | Validasi [config.py](../backend/app/core/config.py) sebelumnya menolak format username Supavisor Session Pooler (`<role>.<project_ref>`) dan belum memaksa URL HTTPS Storage di `production_live`; [session.py](../backend/app/db/session.py) mengirim parameter startup `options` yang berisiko ditolak Supavisor. **Fix:** mengizinkan `<runtime_db_role>.<project_ref>` khusus host `*.pooler.supabase.com`, memaksa URL `https://` + bucket + secret key saat `production_live` & `storage_backend="supabase"`, dan memindahkan `SET statement_timeout = 5000` / `SET TIME ZONE 'UTC'` ke hook SQLAlchemy `connect` (`+ commit()`). |

---

## 4. Review PostgreSQL ([ERD.sql](../docs/ERD.sql) & [migrations.py](../backend/app/db/migrations.py))

- **Isolasi schema & relasi:** Seluruh 12 tabel bisnis + `schema_migrations` berada pada schema non-publik `siaga` dengan `13` constraint `FOREIGN KEY ... ON DELETE RESTRICT`, `CHECK` anti-`NaN`/`Infinity`, batas koordinat bumi `[-90,90]` / `[-180,180)`, serta pengecekan checksum DDL `0001_foundation` saat startup readiness (`/api/v1/ready`).
- **Keamanan peran & trigger:** `grant_runtime` mencabut seluruh hak `PUBLIC`, `anon`, dan `authenticated` (termasuk ACL kolom) dan memastikan `siaga_runtime` bukan anggota owner serta tanpa `CREATE`, `DELETE`, `TRUNCATE`, `UPDATE` `role`/`active`, maupun modifikasi `report_verifications`. Tiga trigger (`guard_report_transition`, `guard_verification`, dan constraint trigger deferrable `require_report_audit`) menjaga transisi moderasi dan audit append-only.
- **Pemeriksaan cloud advisor:** Menunggu pembuatan project Supabase di **Stage 2** (`get_advisors` `security`, `performance`, dan `health`).

---

## 5. Kebersihan Rahasia Git & Inventaris Dependency (SCA)

- **Riwayat Git & Source Scan:** `git log --all --name-only` menunjukkan **0** berkas `.env`, `.pem`, `.key`, atau `.jks` pernah terlacak. Pemindaian pola secret pada berkas source terlacak tidak menemukan token JWT, Supabase secret, GitHub PAT, AWS key, atau private key hardcoded.
- **Inventaris Python 3.15.0 (`backend/requirements.txt`):** `fastapi==0.163.0`, `uvicorn==0.54.0`, `sqlmodel==0.0.50`, `SQLAlchemy==2.1.8`, `pydantic==2.14.3`, `pydantic-settings==2.16.3`, `python-dotenv==1.2.4`, `psycopg[binary]==3.3.9`, `pwdlib[argon2]==0.4.2`, `argon2-cffi==25.1.0`, `PyJWT==2.15.1`, `httpx==0.28.1`, `python-multipart==0.0.34`, `pillow==13.0.0`, `pytest==9.2.0`, `ruff==0.17.5`.
- **Inventaris Flutter (`mobile/pubspec.lock`, direct):** `provider 6.1.5+1`, `go_router 14.8.1`, `http 1.6.0`, `http_parser 4.1.2`, `flutter_map 8.3.2`, `latlong2 0.10.1`, `geolocator 14.1.2`, `image_picker 1.2.4`, `image 4.13.1`, `flutter_local_notifications 23.0.3`, `flutter_secure_storage 11.2.0`, `flutter_lints 6.0.0`.
- **Verifikasi Stage 1 terobservasi:**
  - `ruff check backend scripts` → **`All checks passed!`**
  - `pytest backend/tests -q` → **`542 passed`** (mencakup regresi header keamanan, `SHOW statement_timeout`/`TimeZone`, dan validasi Supavisor pooler)
  - `python backend/scripts/smoke_live.py` → **`1 passed`** (Flutter HTTP → Uvicorn → PostgreSQL terisolasi)
  - `flutter analyze` → **`No issues found!`**
  - `flutter test` → **`118 passed`**
  - `flutter build apk --debug` → berhasil (manifest merger `tools:replace` lolos)
  - `flutter build apk --release --split-per-abi` → berhasil (`app-arm64-v8a-release.apk` **`20.5 MB`** / `21.482.232` byte)

---

## 6. Verifikasi Cloud Live & Fallback Lokal (Stage 2 — 29 November 2026)

1. **Supabase (`siaga-bencana`, Free tier, `ap-southeast-1`):**
   - **URL:** `https://fialmeystfzcoxtgqaie.supabase.co` (`status: ACTIVE_HEALTHY`).
   - **Migrasi & Least-Privilege:** `0001_foundation` (`docs/ERD.sql`, **12 tabel bisnis + `schema_migrations`**) terpasang pada schema non-publik `siaga`; role `siaga_runtime` tanpa atribut superuser/owner (`is_schema_owner_member: false`); hak `PUBLIC`/`anon`/`authenticated` dicabut (`anon_usage: false`, `auth_usage: false`).
   - **Storage Privat:** Bucket `citizen-reports` terpasang dengan `public: false`, batas `2 MiB` (`2097152` byte), dan MIME khusus `image/jpeg`.
   - **Supavisor Session Pooler (`:5432`):** Terverifikasi melalui `aws-0-ap-southeast-1.pooler.supabase.com:5432?sslmode=require` — `database_ready(engine, "siaga_runtime") == True`, `SHOW statement_timeout = 5s`, `SHOW TimeZone = UTC`.
   - **`get_advisors`:** `security` = **0 temuan** (`lints: []`); `health` = **0 temuan** (`lints: []`); `performance` = `24` lint `unused_index` level `INFO` *(normal pada database baru sebelum menerima beban kueri produksi)*.

2. **Railway (`siaga-bencana` / service `siaga-api`, `production_live`):**
   - **URL Publik HTTPS:** `https://siaga-api-production.up.railway.app` (deploy `f9039b03-1beb-4834-830f-373befb8501e` dari commit `9e901ec` berstatus **`SUCCESS`**; `watchPatterns` dibatasi ke `backend/**`, `Dockerfile`, `.dockerignore`, `docs/ERD.sql`).
   - **Health, Ready & Security Headers:** `/api/v1/health` (`200`, `mode: "production_live"`), `/api/v1/ready` (`200`, `status: "ready"`), `/docs` (`200`), dengan header `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy: geolocation=(), camera=(), microphone=()`, `Strict-Transport-Security: max-age=31536000; includeSubDomains`, dan `Cache-Control: no-store`.
   - **Sinkronisasi BMKG Live:** Worker mengisi database produksi dengan **`27`** event `BMKG_TEWS` (`earthquake`, `invalid_count: 0`) dan **`6`** event `BMKG_NOWCAST` (`extreme_weather`, `invalid_count: 0`), serta `/api/v1/events?radius_only=false`, `/api/v1/map/markers?radius_only=false`, dan `/api/v1/me/weather` merespons `200 OK`.
   - **SSE & Storage Privat End-to-End:** `/api/v1/me/notifications/sync?baseline=true` (`200`) + `/api/v1/me/notifications/stream` menerima frame `event: connected` (`200`, `text/event-stream`); unggah JPEG multipart via `POST /api/v1/reports` (`201`) -> `GET /photo-url` (`200`, `expires_in: 300`) -> unduh file JPEG asli dari URL tertandatangani (`200`, `693` byte), sedangkan akses langsung `/storage/v1/object/public/citizen-reports/...` ditolak (`HTTP 400`).
   - **Catatan data uji smoke:** Operasi `DELETE` via Supabase MCP dibatalkan otomatis oleh konfirmasi destruktif klien, sehingga tersisa 3 akun uji `smoke-*@example.test` dan 1 laporan uji `status = 'pending'` (tidak tampil di feed/peta publik) serta 1 berkas JPEG uji `693` byte di bucket privat `citizen-reports` (opsional dibersihkan operator lewat SQL Editor / Dashboard sebelum demo).

3. **Verifikasi Fallback Lokal (`localhost` & `SIMULASI`):**
   - `local_live` (`.env` lokal + PostgreSQL `127.0.0.1:54329`): `/api/v1/health` (`200`, `mode: "local_live"`) dan `/api/v1/ready` (`200`, `status: "ready"`).
   - `simulation` (`APP_MODE=simulation`, `BMKG_SYNC_ENABLED=false` pada DB sementara terisolasi yang langsung dihapus setelah uji): `/api/v1/health` (`200`, `mode: "simulation"`, `is_simulated: true`), `/api/v1/ready` (`200`), pencarian lokasi `LOCAL_FALLBACK` (`1` hasil untuk `surabaya`), dan `/api/v1/me/weather` mengembalikan `null` tanpa akses jaringan.
