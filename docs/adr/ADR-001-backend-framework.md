# ADR-001: Backend Framework

- **Status:** PENDING
- **Date:** 2026-12-04
- **Decision owner:** TBD
- **Approvers:** Pengelola infrastruktur, pemilik aplikasi, dan pengelola keamanan — TBD
- **Related requirements:** NFR-002, AR-002, AR-004, AR-005, AR-006, SEC-001, SEC-006
- **Related infrastructure evidence:** Checklist 07: PHP/Composer, Python App/ASGI, SSH/Git, Cron, resource limits — seluruhnya UNKNOWN

## Context

MVP membutuhkan API untuk otorisasi, indikator, metadata, laporan, audit, dan alur validasi. Laravel API diprioritaskan sebagai kandidat bila cPanel mendukung PHP/Composer secara layak. FastAPI dapat dievaluasi bila Python/ASGI dan operasi prosesnya didukung. Tidak ada bukti hosting yang tersedia; backend belum boleh diimplementasikan.

## Decision Drivers

Kompatibilitas cPanel, keamanan server-side, dukungan dependency, migrasi/deployment, scheduler, logging, maintenability, resource limit, dan kemampuan rollback.

## Considered Options

1. **Laravel API:** memerlukan PHP, extension relevan, Composer, proses deployment yang aman, serta fasilitas cron/queue yang memadai bila digunakan.
2. **FastAPI:** memerlukan Python version yang sesuai, virtual environment, ASGI process manager/restart, dan observabilitas yang layak.
3. **Layanan backend eksternal yang disetujui:** memerlukan persetujuan organisasi, konektivitas, klasifikasi data, serta model operasional yang belum dibahas.

Tidak ada opsi yang dinyatakan didukung saat ini.

## Decision

Belum diputuskan. Bukti hosting dan ADR ini harus disetujui sebelum pembangunan backend dimulai.

## Consequences

Pekerjaan yang diperbolehkan terbatas pada spesifikasi kontrak API konseptual dan pengumpulan bukti. Keputusan akan mengunci toolchain backend, proses deploy, pola job terjadwal, dan kebutuhan dokumentasi operasional.

## Security Implications

Framework terpilih harus menegakkan authz server-side, validasi input, pengelolaan secret, TLS, audit log, dan pemisahan data publik/internal. Tidak ada kredensial atau endpoint produksi yang ditentukan.

## Infrastructure Dependencies

Versi/rincian PHP dan Composer, ekstensi, Python App/ASGI, proses persisten, cron, log, shell access, limits, dan deployment restrictions dari administrator.

## Approval Notes

Menunggu konfirmasi Checklist 07 dan keputusan pengelola KPPN. Status tidak boleh diubah menjadi ACCEPTED tanpa bukti kompatibilitas dan persetujuan tertulis.

