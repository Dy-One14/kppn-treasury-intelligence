# ADR-003: Frontend Deployment

- **Status:** PROPOSED
- **Date:** 2026-12-04
- **Decision owner:** TBD
- **Approvers:** Pengelola infrastruktur dan pemilik aplikasi — TBD
- **Related requirements:** NFR-001, NFR-003, NFR-006, NFR-007, AR-001, AR-008, RM-007
- **Related infrastructure evidence:** Checklist 07: Node/Application Manager, domain/SSL, deployment restrictions, staging/production, resources — UNKNOWN

## Context

Frontend wajib memakai Next.js, React, TypeScript, Tailwind CSS, dan Apache ECharts. Strategi hosting belum dipilih: server-side rendering dengan Node Application Manager, static export pada cPanel, atau opsi lain yang disetujui. Pilihan tidak boleh dibuat hanya berdasarkan asumsi kemampuan cPanel.

## Decision Drivers

Dukungan runtime/build, keamanan, kebutuhan rendering yang belum diputuskan, performa, cache, domain/SSL, kemampuan rollback, staging, resource limit, dan operasional jangka panjang.

## Considered Options

1. **Next.js SSR/Node runtime di cPanel:** memerlukan Node version, Application Manager, restart, logging, process limit, dan deployment Node yang terverifikasi.
2. **Next.js static export:** memerlukan konfirmasi bahwa seluruh kebutuhan UI/routing/auth dapat dipenuhi tanpa server-side frontend; backend tetap diperlukan untuk data internal.
3. **Hosting frontend terpisah yang disetujui:** memerlukan persetujuan organisasi, domain/DNS/TLS, konektivitas API, dan klasifikasi data.

## Decision

Usulan: evaluasi static export dan SSR secara setara setelah Checklist 07 terisi. Belum ada opsi dipilih; status PROPOSED hanya menandai perlunya evaluasi.

## Consequences

Keputusan menentukan pola routing, caching, preview, build artifacts, environment variable publik, observability, dan proses deployment. Tidak boleh menempatkan secret pada bundle frontend.

## Security Implications

Akses internal tetap harus diputuskan API server-side. TLS, security headers, cache policy, asset integrity, source map policy, dan proteksi data pada browser harus direview setelah host diketahui.

## Infrastructure Dependencies

Node/Application Manager, static file hosting, DocumentRoot, build resource, domain/subdomain, SSL, WAF/CDN, writable paths, CI/deploy restrictions, dan staging/production isolation.

## Approval Notes

Menunggu hasil Checklist 07 dan keputusan apakah fitur MVP memerlukan SSR. Tidak ada deployment produksi yang diotorisasi oleh ADR ini.

