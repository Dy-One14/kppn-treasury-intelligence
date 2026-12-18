# Current application release baseline

This repository snapshot is the maintained Streamlit application baseline. It is no longer treated as a disposable demo package.

## Implemented
- Six pages: Executive Dashboard, Monitoring APBN, IKPA Intelligence, Pemantauan Fiskal Regional, Reporting Center, and Admin Data.
- KPPN Lubuk Linggau brand palette and supplied building photo.
- Public IKPA August 2026 dataset: 49 satker, 343 component observations.
- Source Nilai Akhir is retained as supplied; indicator means are descriptive only.
- 2022–2025 workbooks are registered as archives without invented scores.
- Admin password is secret-based; no hardcoded password exists.
- Excel intake validates source schema, selected period, identifiers, numeric ranges, macro presence and upload bounds.
- Persistent upload batches are stored as JSON files on the private GitHub `data` branch when GitHub Secrets are configured.
- Reporting Center generates executive, APBN, IKPA, and regional fiscal reports in XLSX/PDF; XLSX contains all filtered rows and source metadata.
- Public report export requires PUBLIC classification plus Validated and Published metadata; mixed or SIMULATED sources are rejected in public mode.
- Report history stores generated files and metadata on the private GitHub `data` branch when configured.

## Configuration required before enabling online Admin uploads
1. Set `ADMIN_PASSWORD` in Streamlit Secrets.
2. Create the `data` branch in the private GitHub repository.
3. Set `GITHUB_TOKEN`, `GITHUB_REPOSITORY`, and `GITHUB_DATA_BRANCH` in Streamlit Secrets.
4. Test upload, GitHub persistence, reload, replacement of the same period, report creation, and report-history download.
5. Verify public access and confirm that the data owner authorizes every uploaded workbook for publication.

Without GitHub storage configuration, Admin upload is intentionally validation/preview/download only. Streamlit Community Cloud local filesystem is not treated as durable storage.

## Data still not supplied
- APBN and regional fiscal modules continue to use SIMULATED datasets.
- IKPA 2022–2025 supplied workbooks do not contain numeric score tables. Historical trend lines are not generated from these files.

## Operational boundary
This is a public-facing analytical application, not a replacement for approved KPPN production systems. It does not connect to SAKTI, SPAN, or other operational services. A full production service requires approved identity management/RBAC, infrastructure review, monitoring, backup/restore testing, operational ownership, and UAT approval.


## Visual refinement release
- Applied the supplied KPPN Lubuk Linggau logo as an optimized WebP asset.
- Sidebar logo is constrained to a compact maximum size and preserves aspect ratio.
- Removed the placeholder institutional logo from active sidebar/admin branding.
- Refined responsive spacing, cards, buttons, hero sections, and navigation hover states.
- Added subtle entrance/hover motion and honors `prefers-reduced-motion`.
- Removed local Streamlit secrets from the distributable source package. Configure credentials locally or in Streamlit Community Cloud Secrets.
