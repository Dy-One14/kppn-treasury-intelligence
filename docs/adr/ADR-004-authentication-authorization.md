# ADR-004: Authentication and Authorization

- **Status:** PENDING
- **Date:** 2026-12-04
- **Decision owner:** TBD
- **Approvers:** Pemilik keamanan, pemilik aplikasi, pemilik data, pengelola infrastruktur — TBD
- **Related requirements:** FR-009, FR-010, FR-014, NFR-006, SEC-001–SEC-007, SEC-010
- **Related infrastructure evidence:** Checklist 07: domain/SSL, WAF/firewall, staging/production, logging/backup — UNKNOWN

## Context

Peran yang disetujui secara konseptual adalah Super Admin, Data Analyst, Internal Viewer, dan Public Viewer. Detail permission, provisioning, SSO/LDAP versus akun lokal, MFA, password, session, recovery, approval user, dan offboarding semuanya TBD. Pemisahan data publik/internal wajib ditegakkan server-side.

## Decision Drivers

Kebijakan KPPN, kemudahan administrasi, least privilege, auditability, MFA, lifecycle akun, integrasi identitas, keamanan sesi, privasi, dan kelayakan hosting.

## Considered Options

1. **Akun lokal aplikasi:** memerlukan kebijakan password/MFA, reset/recovery, persetujuan akun, pengelolaan lifecycle, dan penyimpanan credential aman.
2. **SSO/LDAP organisasi:** memerlukan endpoint/protokol, ownership, availability, attribut role mapping, callback domain/TLS, dan persetujuan integrasi.
3. **Model hibrid:** memerlukan batas yang jelas antara identitas organisasi dan akun pengecualian; risiko administrasi tambahan harus diterima.

## Decision

Belum diputuskan. Matriks izin rinci dan mekanisme identitas harus disetujui sebelum autentikasi/otorisasi dibangun.

## Consequences

Keputusan menentukan data akun, session, UI login, provisioning, audit log, bantuan pengguna, pengujian akses negatif, dan prosedur incident response.

## Security Implications

Wajib: deny by default, authz pada API/file, perlindungan sesi, TLS, audit access/change, tidak ada secret dalam repository/log, dan pembatasan Public Viewer. Parameter MFA/password/lockout belum ditetapkan.

## Infrastructure Dependencies

Domain/TLS, WAF/rate limit, kemampuan identity provider, outbound connectivity, environment terpisah, log retention, dan change-control hosting.

## Approval Notes

Membutuhkan persetujuan tertulis pengelola keamanan dan pemilik data. Status PENDING berlaku sampai kebijakan dan matriks akses rinci diterima.

