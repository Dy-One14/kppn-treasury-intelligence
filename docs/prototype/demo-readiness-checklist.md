# Demonstration readiness checklist

Use this immediately before the mentor demonstration. This checklist is for a local, synthetic-data prototype—not production acceptance.

## Before starting

- [ ] Run `python -m pytest -q` and record the exact result.
- [ ] Start with `streamlit run prototype/app.py` from the repository root.
- [ ] Confirm the yellow **PROTOTYPE — DATA SIMULATED** banner is visible.
- [ ] Confirm no file from `data/internal/` is present in the demonstration artifact and `KPPN_ALLOWED_CLASSIFICATIONS` is not set to `INTERNAL`.

## Five-page walkthrough

- [ ] Open each page from Streamlit navigation: Executive Dashboard, Monitoring APBN, IKPA Intelligence, Pemantauan Fiskal Regional, Reporting Center.
- [ ] At desktop width, confirm no title, KPI card, table, or chart is clipped.
- [ ] Change period, region and classification filters; confirm KPIs/charts update and clearing a filter shows an understandable no-data state.
- [ ] Expand a metadata panel and confirm source, reporting period, owner, validation status and classification are visible.
- [ ] On IKPA, state explicitly that ranks, averages and warnings are illustrative—not official IKPA results or methodology.

## Reporting and safety

- [ ] In Reporting Center, keep public mode on and show that SIMULATED data is rejected for public export.
- [ ] If demonstrating non-public prototype export, state its classification and synthetic status before downloading Excel/PDF.
- [ ] If testing the Excel inspector, use only an approved harmless `.xlsx`; verify it is not saved and no macro-enabled file is accepted.
- [ ] Do not upload internal data, enter credentials, or present the prototype as production-ready.

## Stop conditions

- [ ] Stop the demonstration if a classification label is missing, a data source is not traceable, a page error appears, or a report marked public contains non-PUBLIC data.
- [ ] Record the issue and use the synthetic fallback only after explaining the limitation to mentors.
