# ADR-002: Database Selection

- **Status:** PENDING
- **Date:** 2026-12-04
- **Decision owner:** TBD
- **Approvers:** Pengelola infrastruktur, pemilik data, pemilik aplikasi — TBD
- **Related requirements:** NFR-002, AR-003, FR-008, FR-012, FR-014, DG-001–DG-006, SEC-009
- **Related infrastructure evidence:** Checklist 07: MySQL/MariaDB, PostgreSQL, backup/restore, storage/resources — UNKNOWN

## Context

Data konseptual mencakup indikator, observasi, sumber, validasi, laporan, wilayah, dan audit event. MySQL/MariaDB serta PostgreSQL adalah kandidat karena kompatibilitas hosting masih belum diketahui. Belum ada skema fisik, volume data, retensi, RPO/RTO, atau kapasitas database yang disetujui.

## Decision Drivers

Ketersediaan engine/versi pada hosting, security patching, backup/restore, privilege model, charset, indexing/query kebutuhan analitik, kuota, operasi/migrasi, dan keterampilan pengelola.

## Considered Options

1. **MySQL/MariaDB:** kandidat kompatibel cPanel; memerlukan bukti engine, versi, privilege, quota, backup, dan akses migrasi.
2. **PostgreSQL:** kandidat bila tersedia dan layak; memerlukan bukti version, extension, quota, backup, dan akses migrasi.
3. **Database eksternal yang disetujui:** memerlukan persetujuan infrastruktur, keamanan koneksi, klasifikasi data, biaya, dan operasi; belum diajukan sebagai keputusan.

## Decision

Belum diputuskan. Tidak ada database, skema fisik, atau migrasi yang dibuat sebelum bukti administrasi tersedia.

## Consequences

Pilihan akan memengaruhi strategi schema/migration, backup, observability, retention, query, akses developer, dan runbook pemulihan. Kamus data v0.1 tetap bersifat konseptual.

## Security Implications

Database harus mendukung least privilege, koneksi terenkripsi bila relevan, backup yang terlindungi, audit yang proporsional, serta pemisahan akses data publik/internal. RPO/RTO dan enkripsi backup adalah TBD.

## Infrastructure Dependencies

Ketersediaan serta versi MySQL/MariaDB/PostgreSQL, disk/inode, ukuran database, remote access, administrasi akun, backup/restore, dan batas koneksi dari Checklist 07.

## Approval Notes

Menunggu bukti hosting dan kebijakan retensi/backup pemilik data. Persetujuan KPPN diperlukan sebelum status ACCEPTED.

