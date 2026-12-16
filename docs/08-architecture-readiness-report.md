# Architecture Readiness Report

**Project:** KPPN Treasury Intelligence  
**Review date:** 4 Desember 2026 (WIB)  
**Scope reviewed:** SRS v0.1 (02), proposed architecture (03), data dictionary (04), security/access control (05), MVP roadmap (06), hosting checklist (07), dan ADR drafts (ADR-001 s.d. ADR-006).  
**Conclusion:** **NOT READY FOR IMPLEMENTATION DECISIONS.** Dokumen discovery dan kerangka keputusan tersedia, tetapi bukti hosting serta sejumlah keputusan KPPN belum tersedia. Tidak ada perubahan requirement yang disetujui pada review ini.

## 1. Ringkasan kesiapan arsitektur

| Area | Kesiapan | Bukti/temuan | Kondisi untuk lanjut |
| --- | --- | --- | --- |
| Frontend stack | Defined, belum tervalidasi hosting | NFR-001 dan AR-001 menetapkan Next.js/React/TypeScript/Tailwind/ECharts; Node/SSR/static hosting masih UNKNOWN. | Konfirmasi Node/Application Manager atau dukungan static export dan deployment. |
| Backend | Pending | ADR-001 tersedia; Laravel/FastAPI belum dipilih sesuai NFR-002. | Konfirmasi PHP/Composer dan Python/ASGI serta operasi cron/log/resource. |
| Database | Pending | ADR-002 tersedia; tidak ada engine/versi/backup yang diketahui. | Konfirmasi database, limit, migrasi, backup/restore, dan akses. |
| Auth/RBAC | Pending design decision | Peran konseptual ada; matriks izin detail serta identity provider belum ada. | Persetujuan ADR-004 dan kebijakan identitas/akses. |
| API boundary | Proposed, belum bertopologi | Pemisahan kontrak API didukung AR-004; same-origin/subdomain/BFF masih terbuka. | Konfirmasi domain/TLS/routing/WAF dan ADR-001/003/004. |
| Data governance | Partially defined | Metadata, klasifikasi, dan status validasi didefinisikan konseptual; sumber/metodologi/retensi belum diberikan. | Pemilik data menyetujui source, indikator, rumus, workflow, dan retensi. |
| Security operations | Pending | Baseline requirement lengkap, tetapi host controls, backup, WAF, MFA, RPO/RTO belum diketahui. | Bukti administrator dan persetujuan kebijakan keamanan. |
| Release readiness | Not ready | Roadmap memiliki gate, tetapi staging, deployment, rollback, CI, dan monitoring belum terverifikasi. | Environment terpisah dan runbook yang dapat diuji. |

## 2. Traceability dan konsistensi

### Konsisten

- SRS NFR-002 dan RM-001 konsisten: backend/database tidak boleh dibangun sebelum ADR infrastruktur disetujui.
- SRS FR-008, FR-009, FR-012–FR-014 konsisten dengan data dictionary, security baseline, serta ADR-004/005/006.
- Prinsip pemisahan data publik/internal konsisten pada SRS, arsitektur, data dictionary, dan security.
- Larangan akses SAKTI/SPAN tanpa otorisasi hadir konsisten pada SRS, arsitektur, security, dan ADR-006.
- Kelima modul MVP dalam SRS selaras dengan roadmap; tidak ada modul tambahan yang dinaikkan menjadi scope MVP.

### Requirement yang belum memiliki desain pendukung yang cukup

| Requirement / kelompok | Gap desain | Tindakan sebelum implementasi |
| --- | --- | --- |
| FR-001–FR-007 | Belum ada information architecture, model query/filter, kontrak endpoint, catalog laporan, atau desain visual detail. | Buat design system, user flow, wireframe, dan API specification setelah ADR infrastruktur disetujui. |
| FR-010 | Peran tersedia, namun permission matrix per tindakan/dataset dan lifecycle akun belum disetujui. | Lengkapi matriks RBAC dan tutup ADR-004. |
| FR-011 | Jalur resmi impor, format, quarantine, batas unggah, dan approval belum ada. | Sahkan data intake specification melalui ADR-006 dan pemilik data. |
| FR-012–FR-014 | State transition, aktor validator/publisher, audit-event schema, dan retensi log belum didesain. | Buat workflow validasi/publikasi serta audit-log specification setelah kebijakan data ditetapkan. |
| NFR-003–NFR-004 | Breakpoint target, browser baseline, dan keputusan aksesibilitas final belum ada. | Tetapkan baseline browser/device dan konfirmasi target WCAG pada fase desain. |
| NFR-005, NFR-007 | SLO, kapasitas, observability, dan response procedure belum dapat ditentukan. | Lengkapi resource checklist dan tetapkan SLO/logging plan. |
| NFR-006, SEC-004 | Secret mechanism spesifik dan prosedur rotasi bergantung host. | Konfirmasi secret/configuration capability dan tulis runbook. |
| SEC-005, SEC-009 | TLS/header, WAF, backup/restore, RPO/RTO belum memiliki bukti infrastruktur. | Konfirmasi administrator dan lakukan verification/restore test sebelum go-live. |
| RM-004–RM-007 | Tool test/scan, CI/CD, staging, serta deployment rollback belum dipilih. | Buat test strategy dan deployment runbook setelah restrictions terverifikasi. |

### Desain yang belum memiliki requirement eksplisit atau masih perlu pengesahan

| Item desain/proposal | Status analisis | Usulan tindak lanjut |
| --- | --- | --- |
| Status \`Published\` pada lifecycle data | Data dictionary menyebutnya usulan, sementara SRS hanya mewajibkan empat status minimum. | Jangan implementasikan sebagai status final sampai pemilik data menyetujui aturan transisi/publikasi; bila diperlukan, ajukan change request SRS. |
| Alternatif hosting frontend terpisah | Disebut sebagai opsi arsitektur, tetapi target deployment cPanel adalah arah saat ini. | Perlakukan hanya sebagai contingency yang memerlukan persetujuan KPPN/infrastruktur; tidak ada requirement baru dibuat. |
| Layanan backend/database/data processing eksternal | Disebut hanya sebagai opsi pertimbangan ADR. | Tidak boleh dimasukkan scope tanpa change/approval untuk data location, cost, security, dan operasi. |
| “Target awal” WCAG 2.2 AA | NFR-004 menetapkannya sebagai target TBD persetujuan. | Tetapkan target formal atau revisi SRS melalui proses persetujuan. |

Tidak ditemukan desain implementasi yang secara langsung bertentangan dengan SRS. Tabel di atas bukan perubahan requirement; ia mencatat gap dan proposal yang harus dikelola melalui review/approval.

## 3. Keputusan tertunda

| ADR | Status | Keputusan yang tertunda | Pemblokir utama |
| --- | --- | --- | --- |
| ADR-001 Backend Framework | PENDING | Laravel API, FastAPI, atau opsi disetujui lain | PHP/Composer, Python/ASGI, cron, resource, deploy policy |
| ADR-002 Database Selection | PENDING | MySQL/MariaDB, PostgreSQL, atau opsi disetujui lain | Availability/version/quota, migration access, backup/restore |
| ADR-003 Frontend Deployment | PROPOSED | Next.js SSR, static export, atau hosting terpisah yang disetujui | Node/Application Manager, static capability, DNS/TLS, build limit |
| ADR-004 Authentication and Authorization | PENDING | SSO/LDAP, akun lokal, atau hibrid; matriks permissions | Kebijakan KPPN, identity provider, MFA/session, lifecycle akun |
| ADR-005 API Separation | PROPOSED | Topologi API, domain/routing, model session/auth | Hasil ADR-001/003/004, DNS/TLS/WAF/reverse proxy |
| ADR-006 Data Processing | PENDING | Bentuk pipeline Python/scheduler/manual curated import | Sumber data berizin, Python/cron, storage/resource, workflow validasi |

## 4. Risiko utama

| Risiko | Dampak | Mitigasi/gate |
| --- | --- | --- |
| Hosting cPanel tidak mendukung runtime atau proses yang diperlukan | Arsitektur yang dipilih tidak dapat dideploy/dioperasikan. | Tutup Checklist 07 dan ADR-001–003 sebelum coding backend/database. |
| Kebocoran data internal melalui UI, API, cache, atau URL berkas | Pelanggaran klasifikasi dan kepercayaan. | ADR-004/005, server-side authorization, test akses negatif, review storage/cache. |
| Sumber/metodologi indikator tidak lengkap | Analitik keliru atau tidak dapat dipertanggungjawabkan. | Gate DG-001/DG-002/RM-003; pemilik data menyetujui metadata dan formula. |
| Policy identitas dan MFA tidak jelas | Akses berlebih, akun tidak dikelola, audit lemah. | Persetujuan security dan ADR-004 sebelum auth implementation. |
| Backup/restore tidak terverifikasi | Kehilangan data atau pemulihan tidak dapat dilakukan. | Bukti kebijakan, runbook, dan restore test untuk menutup SEC-009/RM-007. |
| Tidak ada staging atau environment terisolasi | UAT/deploy berisiko mengganggu produksi atau data internal. | Konfirmasi staging; bila tidak ada, rancang prosedur alternatif yang disetujui, bukan asumsi. |
| Restriksi deployment dan kurangnya Git/SSH | Build/rollback/patching tidak reproducible. | Administrator mengonfirmasi workflow; proyek menyiapkan repository dan release procedure setelahnya. |
| Data demonstrasi disalahartikan sebagai data operasional | Keputusan berbasis data tidak valid. | Enforce penanda demo dalam desain/ekspor dan UAT sesuai FR-013/DG-005. |

## 5. Informasi yang harus diminta kepada administrator

1. PHP/Composer: versi, extension, CLI/SSH, limit resource, kebijakan dependency/deploy.
2. Node.js: versi, Application Manager, SSR/process restart, static hosting, build/runtime limit.
3. Python: versi, Python App/ASGI/Passenger, virtualenv, cron/worker, log dan restart.
4. Database: engine/versi, kuota, privilege, akses migrasi/remote, backup/restore, encryption policy.
5. Akses operasional: SSH/SFTP, Git, deploy hook, writable paths, IP allowlist, change window.
6. Cron: quota/frekuensi, timeout, overlap, log, retry, timezone.
7. Resource/storage: disk/inode/RAM/CPU/bandwidth/upload/timeout dan lokasi berkas writable.
8. Domain/environment: production/staging hostname, DNS ownership, TLS lifecycle, DocumentRoot, redirect.
9. Security platform: WAF/firewall/rate limit, security header ownership, log access, incident escalation.
10. Backup: frequency, retention, encryption, scope, restore process, hasil restore test, RPO/RTO bila ada.
11. Deployment: artefak yang diperbolehkan, package installation policy, symlink, maintenance, rollback, approval.
12. Staging/production: isolasi akun/DB/secret/log/data, akses, dan proses promotion.

## 6. Keputusan yang membutuhkan persetujuan KPPN

- Pemilihan dan penerimaan ADR-001 sampai ADR-006.
- Matrik RBAC rinci, identity provider, MFA, session, account approval dan offboarding.
- Klasifikasi data, aturan publikasi, pemilik data, sumber resmi, formula indikator, dan lifecycle validasi.
- Kebijakan retensi, koreksi/arsip/penghapusan, audit log, backup, RPO/RTO, dan incident response.
- Domain/subdomain, staging, deployment workflow, serta penunjukan pemilik operasional.
- Baseline accessibility, browser/device support, identitas visual, dan kriteria UAT/go-live.
- Setiap integrasi dengan SAKTI/SPAN atau sistem lain, yang tetap di luar ruang lingkup tanpa otorisasi resmi.

## 7. Rekomendasi tahapan berikutnya

1. Kirim Checklist 07 kepada administrator hosting dan kumpulkan bukti tertulis per baris.
2. Adakan review keputusan dengan pengelola infrastruktur, pemilik keamanan, pemilik data, dan pemilik aplikasi.
3. Isi ADR-001, ADR-002, dan ADR-003 terlebih dahulu karena memblokir environment, deployment, dan implementasi.
4. Tutup ADR-004 serta matriks RBAC sebelum merancang autentikasi dan jalur data internal.
5. Validasi sumber/methodology indikator dan workflow data melalui ADR-006; tetap tanpa akses SAKTI/SPAN.
6. Setelah ADR inti diterima, buat design system/wireframe, API specification, data intake specification, test strategy, dan runbook environment.
7. Baru setelah seluruh gate tersebut disetujui, evaluasi persetujuan untuk memulai implementasi frontend/fondasi aplikasi; backend/database tetap tidak dimulai sebelum ADR terkait berstatus ACCEPTED.

## 8. Status akhir review

Architecture discovery siap untuk **pengumpulan bukti dan keputusan ADR**, tetapi belum siap untuk implementasi sistem atau klaim production readiness.

