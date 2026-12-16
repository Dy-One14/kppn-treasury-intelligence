# ADR-005: API Separation

- **Status:** PROPOSED
- **Date:** 2026-12-04
- **Decision owner:** TBD
- **Approvers:** Arsitek/pemilik aplikasi, pemilik keamanan, dan pengelola infrastruktur — TBD
- **Related requirements:** FR-001–FR-015, NFR-001–NFR-008, AR-004, AR-007, SEC-001, SEC-005, SEC-006
- **Related infrastructure evidence:** Checklist 07: domain/SSL, WAF/firewall, Node/PHP/Python, deployment restrictions, staging — UNKNOWN

## Context

Arsitektur v0.1 menyatakan frontend dipisahkan dari kontrak API. Pemisahan tersebut mendukung konsistensi akses data publik/internal, validasi input, audit, dan kemungkinan hosting frontend yang berbeda. Namun bentuk fisik API (same-origin, subdomain, atau layanan terpisah) belum boleh dipilih.

## Decision Drivers

Enforcement server-side, kontrak yang terdokumentasi, CORS/CSRF, operasi/deployment independen, observability, caching, keamanan endpoint, dan kompatibilitas cPanel.

## Considered Options

1. **API backend terpisah secara logis, same-origin secara fisik:** membutuhkan routing/proxy yang dapat diverifikasi dan tetap menegakkan layer server-side.
2. **API pada subdomain/domain terpisah:** membutuhkan DNS, TLS, CORS, firewall/WAF, cookie/session strategy, dan logging yang disetujui.
3. **BFF/framework-coupled route handlers:** bergantung pada keputusan frontend/backend runtime; harus memenuhi kontrak API dan kontrol yang sama.

## Decision

Usulan: pertahankan pemisahan kontrak API dari UI sebagai prinsip. Topologi fisik dan mekanisme auth belum diputuskan.

## Consequences

Spesifikasi API dapat dipersiapkan tanpa mengunci framework. Implementasi perlu mendefinisikan versioning, error format, filter/pagination, data classification, rate limit, dan test contract setelah topologi disetujui.

## Security Implications

API wajib menegakkan RBAC dan klasifikasi, validasi input, rate limiting yang layak, TLS, anti-CSRF bila memakai cookie, CORS minimal, serta error tanpa kebocoran data. Akses berkas tidak boleh diandalkan pada URL tersembunyi.

## Infrastructure Dependencies

DNS/subdomain, TLS, reverse proxy/routing, WAF/rate limiting, log visibility, runtime placement, environment isolation, dan deployment workflow.

## Approval Notes

Status PROPOSED bukan persetujuan topologi. Konfirmasi hosting dan ADR-001/ADR-003/ADR-004 harus tersedia sebelum keputusan final.

