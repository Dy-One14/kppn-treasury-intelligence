# Proposed System Architecture v0.1

**Status:** Usulan konseptual; pilihan runtime, database, dan deployment adalah TBD.  
**Ketergantungan:** hasil audit hosting cPanel dan persetujuan pengelola.

## 1. Prinsip arsitektur

- Web application modular, dengan frontend terpisah dari kontrak API.
- Data publik dan internal dipisahkan melalui klasifikasi, otorisasi, dan jalur publikasi; pemisahan fisik akan diputuskan setelah audit risiko/infrastruktur.
- Tidak ada koneksi langsung ke SAKTI/SPAN tanpa otorisasi resmi.
- Data tidak dipublikasikan sebelum mempunyai metadata dan status validasi yang memenuhi kebijakan.
- Konfigurasi dan secret berada di luar repository.

## 2. Arsitektur logis yang diusulkan

\`\`\`text
Browser pengguna
  └─ Frontend Next.js (UI, visualisasi ECharts, route guards)
       └─ API backend [Laravel atau FastAPI — TBD]
            ├─ layanan autentikasi dan RBAC
            ├─ layanan indikator, laporan, metadata, audit
            ├─ pipeline validasi/normalisasi Python [bentuk eksekusi TBD]
            └─ database relasional [MySQL/MariaDB atau PostgreSQL — TBD]
                 └─ penyimpanan laporan/berkas [TBD]

Sumber data resmi yang diizinkan
  └─ proses impor/API terotorisasi [TBD] → validasi → review → publikasi
\`\`\`

Frontend dapat di-host terpisah atau pada environment yang sama dengan backend; opsi ini belum dipilih. Komponen pada diagram adalah batas konseptual, bukan komitmen topologi produksi.

## 3. Kebutuhan arsitektur

| ID | Deskripsi | Prioritas | Acceptance criteria |
| --- | --- | --- | --- |
| AR-001 | Frontend menggunakan Next.js, React, TypeScript, Tailwind CSS, dan Apache ECharts. | Must | Dokumen build dan dependency lock membuktikan stack; visualisasi mematuhi kebutuhan aksesibilitas SRS. |
| AR-002 | Backend dievaluasi melalui ADR setelah hosting disurvei, dengan Laravel API sebagai opsi pertama untuk cPanel dan FastAPI bila ASGI/proses Python layak. | Must | ADR mencatat bukti kemampuan hosting, alternatif, risiko, biaya operasional, dan keputusan yang disetujui sebelum implementasi backend. |
| AR-003 | Basis data relasional dipilih melalui ADR berdasarkan ketersediaan, fitur, backup, dan dukungan hosting. | Must | ADR database mencantumkan versi target, mekanisme migrasi, backup/restore, batas layanan, dan alasan pilihan. |
| AR-004 | Kontrak API dipisahkan dari implementasi dan terdokumentasi sebelum integrasi frontend-backend. | Must | Spesifikasi API berisi skema request/response, autentikasi, kode error, pagination/filter, serta aturan klasifikasi data; direview pemilik teknis. |
| AR-005 | Pipeline data menerapkan validasi dan normalisasi sebelum data dapat menjadi Validated atau Published. | Must | Uji data contoh menunjukkan penolakan metadata/format tidak lengkap, pencatatan hasil validasi, dan tidak ada publikasi otomatis untuk data belum tervalidasi. |
| AR-006 | Operasi batch/penjadwalan hanya diterapkan jika hosting mendukung cron/worker secara andal. | Must | Keputusan mencantumkan scheduler/queue, batas proses, retry, logging, dan pemulihan; bila tidak tersedia ada alternatif disetujui. |
| AR-007 | Berkas laporan disimpan dan disajikan melalui mekanisme akses yang mempertahankan klasifikasi datanya. | Must | Uji akses membuktikan berkas internal tidak dapat diunduh dengan URL langsung oleh Public Viewer; retensi dan storage provider adalah TBD. |
| AR-008 | Rencana deployment mendukung staging, rollback, dan verifikasi pascadeploy sesuai fasilitas hosting. | Should | Runbook deployment memuat lingkungan, langkah build/publish, smoke test, rollback, dan pemilik persetujuan; kemampuan staging adalah TBD. |

## 4. Keputusan yang harus ditutup sebelum implementasi

| Keputusan | Status | Bukti yang dibutuhkan |
| --- | --- | --- |
| Platform backend | TBD | PHP/Composer/extensions, Python/ASGI, SSH, kebijakan proses, batas sumber daya. |
| Database | TBD | Engine/versi, akses migrasi, kuota, backup, restore, akses remote. |
| Identitas pengguna | TBD | akun lokal versus SSO/LDAP, MFA, provisioning, offboarding. |
| Hosting frontend | TBD | Node/static export/SSR yang diizinkan, DocumentRoot, SSL, cache/CDN. |
| Penyimpanan berkas | TBD | kuota, kontrol akses, backup, tipe berkas, pemindaian malware. |
| Proses data Python | TBD | runtime, paket yang diizinkan, scheduler, isolasi environment, observabilitas. |

## 5. Bukan bagian dari keputusan v0.1

Dokumen ini tidak mengesahkan endpoint, schema fisik, akses jaringan, kredensial, atau integrasi layanan eksternal. Semua artefak tersebut dibuat setelah keputusan infrastruktur dan kebutuhan pemilik data disetujui.

