# Prototype test report

## Automated coverage

`tests/test_services.py` covers APBN realization calculation, zero/missing
denominators, required metadata, classification mismatch rejection, restrictive
classification propagation, public-report exclusion, Excel/PDF signatures,
regional aggregation, illustrative IKPA metadata, ranking/early warning,
reference mapping, and safe Excel template validation.

## Manual demonstration checks

Before presenting, start Streamlit and verify navigation to all five pages,
period/region/classification filters, chart/table alternatives, visible
SIMULATED labels, metadata expanders, rejected public export, and accepted
non-public prototype export. Record the actual test command/result below after
each run; no production-readiness claim follows from a passing result.

## Current implementation status

Automated final run: `python -m pytest -q` on 4 December 2026 (WIB): **14
passed**. Compile and data-load smoke checks passed (`3` metadata records,
`18` APBN, `36` IKPA, and `36` fiscal observations); the illustrative warning
service returned nine expected synthetic decline flags. Streamlit returned HTTP
200 locally. This result never establishes production readiness.

All five page scripts were also executed in Streamlit bare-mode validation with
no application exception. Bare-mode `ScriptRunContext` and width migration
messages are expected from Streamlit and do not occur as user-facing failures
when the application is launched normally.
