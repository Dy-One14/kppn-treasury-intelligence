# Prototype quality-assurance report v0.1

**Review date:** 4 December 2026 (WIB)  
**Scope:** Local Streamlit proof of concept only. This review does not certify production security, official methodology, or deployment readiness.

## Evidence and exact results

| Check | Result | Evidence |
| --- | --- | --- |
| Complete automated suite | PASS | `python -m pytest -q` → **29 passed in 9.88s**. |
| Python compilation | PASS | `python -m compileall -q prototype` completed successfully. |
| Five page render checks | PASS | Streamlit `AppTest` loaded every page with zero page exceptions. Chart counts were 1 / 2 / 2 / 3 / 0; Reporting Center is tabular by design. |
| Filter behavior and empty state | PASS | Executive period filter changed KPI values; clearing APBN classification produces its no-data message. |
| Reporting behavior | PASS | SIMULATED data is rejected in public-report mode; non-public prototype mode renders Excel and PDF download controls. |
| Report bytes | PASS | Unit tests verify an XLSX ZIP payload and a PDF payload are generated. Browser file-save flow was not tested. |
| Local Streamlit server | PASS | Prior smoke test returned local HTTP 200. |

## Functional module review

| Module | Tested result |
| --- | --- |
| Executive Dashboard | PASS — five KPI cards, monthly chart, regional table, source metadata, and period filter update were exercised. |
| Monitoring APBN | PASS — pagu/realisasi/sisa/percent are safe for empty/zero denominators; chart and empty-filter state were exercised. |
| IKPA Intelligence | PASS — illustrative ranking, distribution, top/bottom satker, and decline warning calculations were tested. It explicitly warns that it is not official methodology. |
| Regional Fiscal Monitoring | PASS — three Plotly comparison/composition/trend charts and regional aggregate table render with classified synthetic data. |
| Reporting Center | PASS — public denial and non-public Excel/PDF controls were exercised. A public report with qualifying PUBLIC fixture data is allowed by the service-layer test. |

## Data governance review

PASS: the default dataset is visibly `SIMULATED`; the actual data folder has metadata for every bundled dataset; invalid/missing/mismatched classification, duplicate metadata IDs, zero/missing budget values, and missing source IDs are rejected or handled safely. File-loader testing created isolated PUBLIC and INTERNAL fixtures, confirmed record provenance remained present, and verified mixed classification resolves to `INTERNAL`. The public-report pathway rejects SIMULATED and INTERNAL data and accepts only PUBLIC + Validated + Published fixture data.

The repository deliberately contains no operational PUBLIC or INTERNAL observations. Therefore, a real authorised-public report was not exercised and must be tested by the data owner before such a demonstration.

## Excel intake security review

PASS: only `.xlsx` is accepted; bytes must be a ZIP-based workbook; size, archive-member, and decompressed-size limits apply; macro extensions and an embedded `vbaProject.bin` member are rejected; only one approved worksheet name is allowed; grouped headers are required and duplicates rejected; indicator cells must be numeric or empty; malformed workbooks are rejected. OpenPyXL uses `read_only=True`, `data_only=True`, and `keep_vba=False`; the upload is neither executed nor persisted.

Limitation: this is a structural *inspection* tool, not an authorised data import path. It does not accept metadata/classification inside the Excel file; any future ingestion must pass the separate dataset metadata validator and an approved workflow.

## IKPA analytics review

The code calculates mean supplied indicator scores, dense ranks by supplied period, indicator min/mean/max distribution, and a negative change across the last two available ISO-style periods. The supplied score values themselves are synthetic. No official weights, formulas, thresholds, or IKPA decisions are claimed or inferred. The early-warning result is demonstrative triage only.

## Repository/security review

PASS: no credential-pattern match was found in prototype source or requirements; no reference data artifact was found in the workspace; `data/internal/` contains only its README; `.gitignore` excludes internal data, local secrets, environments and Python caches. The code has no GitHub/PyGithub dependency, hard-coded password, production authentication, production database, or SAKTI/SPAN call.

NOT TESTED: `git status` and `git check-ignore` could not be run because the Git executable is unavailable in this environment. `.gitignore` was reviewed statically, but its enforcement should be confirmed in a Git-enabled checkout.

## Issues found and fixed during QA

1. Clearing a multiselect previously behaved like no filter and retained all records. `filter_frame` now treats an explicit empty selection as no data; regression coverage was added.
2. Excel validation lacked worksheet-name, duplicate-header, and numeric-cell controls. These controls and regression tests were added.
3. Streamlit emitted an obsolete `use_container_width` warning. It was replaced by supported `width="stretch"` usage.

## Not tested / recommendations

- Native desktop/browser automation was unavailable (native pipe connection failed), so a human should perform the visual desktop checklist below before the mentor session. Automated Streamlit page rendering was completed.
- Test actual browser download/save behavior and an authorised PUBLIC dataset in the intended demonstration environment.
- Do not use this prototype with internal data on a public host. Production access control, secure ingestion, audit logs, and the pending ADR decisions remain prerequisites for any operational system.

## Demonstration readiness decision

**CONDITIONALLY READY FOR A SYNTHETIC, LOCAL MENTOR DEMONSTRATION.** The functional and governance controls exercised above pass. It is not approved for production, public deployment with data, or internal-data demonstration until the outstanding manual checklist, data-owner approval, and architecture/security gates are completed.
