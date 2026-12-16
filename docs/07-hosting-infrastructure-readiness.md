# Hosting Infrastructure Readiness Checklist

**Project:** KPPN Treasury Intelligence  
**Status dokumen:** Awaiting administrator confirmation  
**Aturan status:** \`UNKNOWN\` berarti bukti belum diterima; \`SUPPORTED\` atau \`NOT SUPPORTED\` hanya boleh diisi setelah konfirmasi tertulis atau bukti teknis dari administrator.

## Cara penggunaan

Administrator mengisi kolom **Hasil konfirmasi administrator** dengan nilai, batasan, versi, tautan bukti, dan tanggal konfirmasi. Setiap perubahan status harus direview pada ADR terkait. Kolom kosong atau **Belum dikonfirmasi** bukan bukti dukungan.

| Area | Parameter yang harus diverifikasi | Status | Informasi yang dibutuhkan | Hasil konfirmasi administrator | Dampak terhadap keputusan arsitektur |
| --- | --- | --- | --- | --- | --- |
| PHP dan Composer | Versi PHP; ekstensi (mis. PDO, mbstring, openssl, fileinfo); Composer; CLI/SSH; DocumentRoot; batas proses | UNKNOWN | Versi dan daftar extension, cara menjalankan Composer, batas memory/timeouts, akses shell | Belum dikonfirmasi | Menentukan kelayakan Laravel API, build/deploy, migrasi, dan queue/command. |
| Node.js dan Application Manager | Versi Node; Node.js Selector/Application Manager; SSR; build di server; static export; process restart | UNKNOWN | Versi, panel yang tersedia, apakah Node dapat berjalan persisten, batas build/runtime | Belum dikonfirmasi | Menentukan Next.js SSR versus static export dan lokasi build frontend. |
| Python App dan ASGI | Python App/Selector; versi Python; WSGI/ASGI; Passenger/Gunicorn/Uvicorn; virtualenv; background process | UNKNOWN | Mekanisme menjalankan ASGI, dukungan proses persisten/restart, paket dan batas resource | Belum dikonfirmasi | Menentukan apakah FastAPI atau worker Python layak di hosting. |
| MySQL/MariaDB | Engine/versi; charset/collation; kuota; akses remote; backup/restore; user privilege; koneksi simultan | UNKNOWN | Engine/versi, batas ukuran, akses admin/migrasi, kebijakan backup, parameter koneksi aman | Belum dikonfirmasi | Kandidat database relasional; memengaruhi migrasi, indexing, dan strategi operasi. |
| PostgreSQL | Ketersediaan; versi; kuota; akses remote; extension; backup/restore; user privilege | UNKNOWN | Konfirmasi tersedia/tidak, versi, limit, akses, prosedur backup/restore | Belum dikonfirmasi | Menentukan apakah PostgreSQL dapat dipertimbangkan dalam ADR database. |
| SSH dan Git | SSH/SFTP; shell policy; key-based auth; Git; outbound access; deploy hooks | UNKNOWN | Metode akses, hak direktori, Git/SSH availability, IP allowlist, larangan command | Belum dikonfirmasi | Menentukan workflow CI/CD, deployment, pengelolaan artefak, dan rollback. |
| Cron Jobs | Cron tersedia; frekuensi minimum; batas durasi; output log; overlap policy; command yang diizinkan | UNKNOWN | Quota cron, timezone, contoh command, log/retry, batas jumlah proses | Belum dikonfirmasi | Menentukan scheduler validasi/impor, pekerjaan laporan, dan alternatif manual/eksternal. |
| Storage dan resource limits | Disk; inode; RAM; CPU; bandwidth; worker/process limit; upload/file size; timeout | UNKNOWN | Kuota dan limit per account/app, limit request, lokasi writable, pengukuran penggunaan | Belum dikonfirmasi | Menentukan kapasitas laporan, indeks, caching, concurrency, dan target kinerja. |
| Domain, subdomain, SSL | Domain resmi; DNS owner; subdomain; TLS provisioning/renewal; redirect; HSTS; certificate policy | UNKNOWN | Domain/subdomain yang disetujui, metode DNS, TLS, staging hostname, timeline aktivasi | Belum dikonfirmasi | Menentukan URL production/staging, callback auth bila ada, dan konfigurasi keamanan transport. |
| WAF dan firewall | WAF/CDN; firewall; IP allowlist; rate limiting; outbound restriction; security headers | UNKNOWN | Produk/konfigurasi, rule ownership, exception procedure, log access, port restrictions | Belum dikonfirmasi | Menentukan lapisan perlindungan, API exposure, upload policy, dan incident response. |
| Backup dan restore | Frekuensi; cakupan database/berkas; retensi; lokasi; enkripsi; akses; uji restore; RPO/RTO | UNKNOWN | Kebijakan dan bukti backup, proses permintaan restore, biaya/limit, hasil restore terakhir | Belum dikonfirmasi | Menentukan pemenuhan SEC-009, desain pemulihan, dan runbook rilis. |
| Deployment restrictions | Writable path; symlink; build artifacts; maintenance mode; web root; vendor/node_modules policy; dependency installation | UNKNOWN | Larangan/perizinan deployment, change window, approval, rollback, package install policy | Belum dikonfirmasi | Menentukan bentuk paket deploy, pipeline, permission model, dan strategi rollback. |
| Environment staging dan production | Environment terpisah; akun/DB/secret/log terpisah; data policy; access control; promotion route | UNKNOWN | Ada/tidaknya staging, isolasi, hostname, resource, database, prosedur promosi | Belum dikonfirmasi | Menentukan kemampuan uji aman, UAT, verifikasi pascadeploy, dan RM-007. |

## Bukti minimum untuk menutup checklist

- Tangkapan/ekspor panel atau pernyataan administrator bertanggal untuk setiap area.
- Versi dan limit yang nyata, bukan sekadar nama fitur panel.
- Konfirmasi hak akses dan pembatasan untuk akun aplikasi.
- Bukti prosedur backup/restore dan staging bila diklaim tersedia.
- Nama pemilik layanan serta jalur eskalasi perubahan/insiden.

Tidak ada nilai pada checklist ini yang dapat dianggap telah didukung sebelum administrator mengonfirmasinya.

