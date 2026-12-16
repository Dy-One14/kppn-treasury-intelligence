# ADR-006: Data Processing and Validation

- **Status:** PENDING
- **Date:** 2026-12-04
- **Decision owner:** TBD
- **Approvers:** Pemilik data, pemilik aplikasi, pengelola keamanan, pengelola infrastruktur — TBD
- **Related requirements:** FR-008, FR-011, FR-012, FR-013, FR-014, AR-005, AR-006, DG-001–DG-006, RM-003
- **Related infrastructure evidence:** Checklist 07: Python App/ASGI, cron, storage/resources, deployment restrictions, backup/restore — UNKNOWN

## Context

Python dan Pandas direncanakan untuk validasi/normalisasi data, tetapi bentuk eksekusi belum dipilih. Sumber data operasional, jalur impor, format, volume, pemilik, frekuensi, serta otorisasi belum tersedia. Tidak ada akses SAKTI/SPAN dalam ruang lingkup tanpa otorisasi resmi.

## Decision Drivers

Otorisasi sumber, data classification, validasi metadata wajib, reproducibility, jadwal, resource, auditability, error recovery, keamanan unggahan, dan operasional di cPanel.

## Considered Options

1. **Pemrosesan Python terjadwal di hosting:** membutuhkan Python runtime, dependency isolation, cron, log, resource limit, retry, dan prosedur operasional.
2. **Pemrosesan pada layanan eksternal yang disetujui:** membutuhkan persetujuan keamanan, lokasi data, konektivitas, biaya, monitoring, dan lifecycle akses.
3. **Impor/manual batch yang dikurasi:** memerlukan prosedur validator, format baku, audit trail, dan kontrol perubahan; dapat menjadi sementara bila automation tidak tersedia.

## Decision

Belum diputuskan. Yang ditetapkan hanya aturan bahwa data harus divalidasi dan dinormalisasi sebelum dapat berstatus Validated atau dipublikasikan.

## Consequences

Keputusan menentukan kontrak impor, format berkas, quarantine/rejection, scheduler, retry, pemilik validasi, audit event, dan dokumentasi runbook. Tidak ada pipeline atau integrasi data yang diimplementasikan oleh ADR ini.

## Security Implications

File/input harus divalidasi dan dibatasi; source credential tidak dicatat; data demo diberi label; data internal tidak diekspor ke jalur tak disetujui; status validasi/publikasi harus dikontrol server-side.

## Infrastructure Dependencies

Python version/package policy, virtual environment, cron/worker, storage/upload limits, log access, backup, network egress, serta bukti sumber data yang diizinkan.

## Approval Notes

Memerlukan keputusan pemilik data mengenai sumber/metodologi dan konfirmasi administrator mengenai runtime. Status PENDING sampai kedua bukti tersedia.

