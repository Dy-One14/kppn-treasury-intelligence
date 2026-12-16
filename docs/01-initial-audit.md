# Audit Awal — KPPN Treasury Intelligence

Tanggal audit: 4 Desember 2026 (WIB)  
Status: tahap discovery — belum ada implementasi yang dibuat.

## Ruang lingkup

Audit ini mencakup workspace lokal yang tersedia, toolchain pengembangan, dan
artefak proyek/hosting yang dapat diperiksa tanpa mengakses sistem internal
Kementerian Keuangan maupun infrastruktur eksternal.

## Temuan workspace

| Area | Hasil | Dampak |
| --- | --- | --- |
| Isi repository | Direktori proyek kosong (0 item) | Belum ada basis kode, konfigurasi, SRS, skema, atau data untuk direview. |
| Version control | Perintah `git` tidak tersedia pada PATH | Status riwayat, branch, dan perubahan tidak dapat diaudit dari mesin ini. Repository Git perlu diinisialisasi atau disediakan setelah Git tersedia. |
| Node.js | Node.js `v22.20.0`, npm `10.9.3` tersedia | Memadai untuk memulai frontend Next.js setelah dependensi dapat dipasang. |
| Python | Python `3.13.7` tersedia | Memadai untuk pipeline validasi/normalisasi data; kompatibilitas setiap pustaka perlu diuji saat dependensi dipilih. |
| PHP dan Composer | Tidak tersedia | Backend Laravel tidak dapat dibangun atau diuji secara lokal sebelum PHP dan Composer dipasang. |
| Klien MySQL/PostgreSQL | Tidak tersedia | Konektivitas, migrasi, dan performa database belum dapat divalidasi secara lokal. |
| Registry npm | Pemeriksaan paket tidak selesai karena npm tidak dapat menulis ke cache pengguna (`EPERM`) | Dependensi frontend belum dapat dipasang sampai akses/cache npm diperbaiki atau dikonfigurasi ke lokasi yang dapat ditulis. |
| Hosting/domain | Tidak ada kredensial, spesifikasi, atau konfigurasi yang tersedia | Kelayakan cPanel, Laravel, database, cron, queue, dan strategi deployment belum dapat disimpulkan. |

## Keputusan yang belum boleh dibuat

1. Backend utama belum ditetapkan. Laravel API menjadi kandidat awal hanya jika
   hosting menyediakan PHP versi yang sesuai, Composer/SSH atau alur deploy yang
   aman, ekstensi yang diperlukan, scheduler/cron, serta database yang memadai.
2. FastAPI belum dapat dipilih tanpa konfirmasi dukungan proses Python persisten
   (misalnya Passenger/WSGI/ASGI), reverse proxy, virtual environment, dan
   kebijakan restart pada hosting.
3. MySQL/MariaDB versus PostgreSQL belum dapat dipilih tanpa versi, batas sumber
   daya, akses migrasi, backup, dan ketersediaan pada hosting.
4. Tidak ada data operasional yang boleh dibuat atau diimpor sebelum sumber data,
   klasifikasi publik/internal, pemilik data, dan otorisasi tertulis ditetapkan.

## Rekomendasi tahap berikutnya

1. Kumpulkan jawaban pada daftar kebutuhan dan hosting di bawah.
2. Sediakan atau siapkan lingkungan lokal minimal: Git, PHP + Composer (bila
   Laravel dipilih), dan satu engine database yang sama dengan target hosting.
3. Setelah hosting tervalidasi, susun SRS, arsitektur keputusan (ADR), model
   data, matriks peran, dan backlog MVP untuk ditinjau sebelum coding dimulai.

## Informasi yang diperlukan

### Hosting dan operasi

- Jenis hosting dan panel yang disetujui (cPanel/shared hosting, VPS, atau
  platform lain), beserta versi OS dan panel.
- Versi PHP, ekstensi PHP yang tersedia, akses Composer/SSH, DocumentRoot yang
  dapat diatur, serta dukungan cron, queue worker, cache, dan email/SMTP.
- Dukungan Python/ASGI atau Passenger, bila FastAPI ingin dievaluasi.
- Pilihan serta versi MySQL/MariaDB dan PostgreSQL; batas database, akses remote,
  ukuran penyimpanan, dan kebijakan backup/restore.
- Batas CPU/RAM/proses, SSL/TLS, WAF, IP allowlist, logging, monitoring, dan
  prosedur deployment/rollback yang diizinkan.
- Domain/subdomain target dan apakah tersedia lingkungan staging terpisah.

### Kebutuhan bisnis dan data

- Modul mana yang termasuk MVP pertama, urutan prioritasnya, dan pemilik bisnis
  untuk setiap modul.
- Daftar indikator/KPI, definisi, rumus, periode, satuan, sumber resmi, frekuensi
  pembaruan, serta penanggung jawab validasinya.
- Jalur data yang resmi dan diizinkan (berkas ekspor, API resmi, atau input
  terkurasi); aplikasi tidak akan mengakses SAKTI/SPAN tanpa otorisasi tertulis.
- Klasifikasi setiap dataset dan indikator: publik, internal, rahasia terbatas,
  serta aturan retensi dan anonimisasi.
- Volume data awal dan proyeksi, format sumber (CSV/XLSX/API), mekanisme koreksi,
  dan kebutuhan audit trail.

### Akses, keamanan, dan kepatuhan

- Daftar peran pengguna, kewenangan per modul/dataset, serta apakah SSO/LDAP
  diperlukan atau akun lokal diizinkan.
- Kebijakan kata sandi, MFA, durasi sesi, approval akun, dan proses offboarding.
- Standar keamanan/kepatuhan yang wajib diikuti, termasuk klasifikasi informasi,
  retensi log, dan kebutuhan audit.
- Pemilik aplikasi, operator, administrator, serta jalur eskalasi insiden.

### Produk dan penerimaan

- Bahasa antarmuka, kebutuhan aksesibilitas, browser/perangkat minimum, dan
  identitas merek yang boleh digunakan (logo, panduan warna, tipografi).
- Contoh laporan yang wajib dihasilkan, format ekspor, prosedur persetujuan, dan
  kriteria penerimaan MVP.

## Batasan audit

Tidak dilakukan akses ke server hosting, domain, SAKTI, SPAN, database produksi,
atau data KPPN. Karena itu, audit ini bukan persetujuan arsitektur ataupun
pernyataan bahwa aplikasi siap produksi.
