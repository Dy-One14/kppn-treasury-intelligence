# MVP Development Roadmap v0.1

**Status:** Rencana berbasis dependensi, bukan komitmen tanggal. Estimasi durasi, tim, dan tanggal rilis adalah TBD sampai ruang lingkup dan hosting disetujui.

## 1. Urutan fase dan deliverable

| Fase | Hasil yang dapat diperiksa | Prasyarat keluar |
| --- | --- | --- |
| 0. Discovery | Audit awal, SRS v0.1, arsitektur usulan, kamus data, baseline keamanan | pemilik bisnis/teknis menelaah dan memberi keputusan TBD prioritas |
| 1. Infrastruktur | ADR backend/database/deployment, environment lokal/staging, runbook awal | kemampuan cPanel, domain, database, dan keamanan terverifikasi |
| 2. Desain produk | design system, wireframe/prototype, matriks navigasi, spesifikasi API konseptual | identitas merek, aksesibilitas, dan scope indikator MVP disetujui |
| 3. Fondasi aplikasi | skeleton frontend, autentikasi/RBAC sesuai keputusan, observabilitas dasar | review arsitektur dan keamanan lulus |
| 4. Modul MVP | Executive Dashboard, APBN, IKPA, Fiskal Regional, Reporting Center | data ber-metadata, test fungsional, dan review pemilik data lulus |
| 5. Hardening | automated test, security review, performance test, UAT | seluruh defect kritis ditutup atau di-waiver tertulis |
| 6. Rilis | production build, deployment cPanel, verifikasi domain, dokumen operasi | change approval, backup/rollback, dan monitoring terverifikasi |

## 2. Kebutuhan roadmap

| ID | Deskripsi | Prioritas | Acceptance criteria |
| --- | --- | --- | --- |
| RM-001 | Tidak ada pembangunan backend atau database sebelum keputusan infrastruktur tercatat dalam ADR yang disetujui. | Must | Review milestone membuktikan ADR backend/database/deployment disetujui sebelum pekerjaan implementasi tersebut dimulai. |
| RM-002 | Tiap fase menghasilkan artefak yang dapat diperiksa oleh pemilik terkait. | Must | Artefak fase tersimpan, memiliki versi/tanggal, reviewer, serta keputusan lanjut/perbaikan. |
| RM-003 | Backlog MVP hanya memasukkan indikator dengan sumber, periode, definisi, klasifikasi, dan status validasi teridentifikasi. | Must | Setiap user story data ditautkan ke metadata; item dengan metadata belum lengkap ditandai blocked/TBD. |
| RM-004 | Pengujian mencakup unit, integrasi, end-to-end untuk alur kritis, akses berbasis peran, dan pemeriksaan aksesibilitas. | Must | Laporan pengujian menunjukkan cakupan skenario kritis, hasil, defect, dan keputusan rilis. Target cakupan numerik TBD. |
| RM-005 | Security review dilakukan sebelum UAT dan sebelum rilis produksi. | Must | Review mencakup auth/RBAC, validasi input, secret scan, dependency scan bila tersedia, dan konfigurasi deployment; temuan kritis ditutup atau di-waiver tertulis. |
| RM-006 | UAT menggunakan data yang berizin dan terklasifikasi dengan benar; data demonstrasi diberi label. | Must | Bukti UAT menunjukkan sumber data, klasifikasi, status validasi, peserta, kasus uji, dan persetujuan/temuan. |
| RM-007 | Rilis cPanel memiliki runbook install, konfigurasi environment, backup, rollback, monitoring, dan troubleshooting. | Must | Runbook diuji pada staging atau environment ekuivalen yang disetujui; keterbatasan hosting didokumentasikan. |
| RM-008 | Go-live memerlukan persetujuan pemilik bisnis, data, keamanan, dan pengelola infrastruktur. | Must | Checklist go-live disetujui sesuai prosedur organisasi; daftar approver dan media persetujuan TBD. |

## 3. Backlog modul MVP tingkat tinggi

| Modul | Cakupan MVP | Ketergantungan utama | Status |
| --- | --- | --- | --- |
| Executive Dashboard | KPI tervalidasi, filter periode/wilayah, ringkasan dan drill-down yang disetujui | definisi KPI, data publik/internal, desain UI | TBD |
| Monitoring APBN | Indikator APBN, metadata, visual dan tabel aksesibel | metodologi indikator dan sumber resmi | TBD |
| IKPA Intelligence | Skor/komponen yang disetujui dan status data | metodologi IKPA, otorisasi data | TBD |
| Regional Fiscal Monitoring | Perbandingan tiga wilayah kerja | indikator fiskal, kode wilayah, periode | TBD |
| Reporting Center | katalog, filter, preview/unduh terotorisasi | klasifikasi laporan dan storage | TBD |

## 4. Gate keputusan berikutnya

Sebelum Fase 1 dapat dimulai, pengelola perlu memberikan spesifikasi cPanel (PHP/Composer, Node/SSR atau static hosting, Python/ASGI, database, cron, SSH, kuota, SSL, backup), domain dan staging, kebijakan identitas, serta pemilik beserta referensi sumber data. Ketiadaan salah satu keputusan ini tidak boleh diisi dengan asumsi implementasi.

