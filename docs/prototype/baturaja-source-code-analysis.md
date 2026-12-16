# Baturaja source-code analysis

## Scope and handling

Reviewed reference: `KinerjaKeuanganSatkerBaturaja-main.zip`, specifically
`ikpa_dashboard.py`, its requirements file, and the two templates. The archive
is a technical reference only. Its workbook data has not been extracted into
this repository, and no Baturaja values are used by the Lubuk Linggau prototype.

## Application structure

The reference is one large Streamlit script with three routed pages: dashboard,
internal trend/early-warning, and administration. State is held in
`st.session_state` (`data_storage`, reference data, activity log and an
authentication flag). The dashboard and admin functions combine UI, parsing,
analytics, persistence, authorization, and error presentation in one module.

## Data processing and Excel parsing

`process_excel_file` reads a sheet without headers, takes the month from row 2,
and processes observations in repeating four-row groups starting at row 5:
`Nilai`, `Bobot`, `Nilai Akhir`, and `Nilai Aspek`. It copies selected values
from fixed column positions and stores weight/weighted-value dictionaries. It
sorts supplied `Nilai Akhir` descending and assigns sequential ranks.

Its template has grouped headings in rows 3–4, at least 17 columns, and fields
such as Kode Satker, Revisi DIPA, Deviasi Halaman III DIPA, Penyerapan Anggaran,
Capaian Output, Nilai Total, Konversi Bobot, dispensasi, and Nilai Akhir.
The reference template visibly supplies example weights and values. The code
does **not** recalculate Nilai Akhir from source indicator values: it reads the
workbook-supplied value. Thus its ranks are ranks of supplied values, not a
verified independent official IKPA formula.

## Rankings, trends and early warning

- Dashboard ranking charts select top/bottom satker from the supplied final
  score. The periodic table ranks by the latest available monthly or end-of-
  quarter period; rank 1 is highest using dense ranking.
- Month aliases are normalised (for example spelling variants) before trend
  tables are pivoted. Quarterly display uses March, June, September and
  December snapshots, rather than a recalculated quarterly aggregation.
- The internal page flags selected satker when its supplied metric falls from
  the previous available period to the latest one. It also highlights UP/TUP
  and Capaian Output values below 100.

These are useful presentation and triage patterns, not evidence of current
official IKPA methodology, thresholds, weights, or publication policy.

## Reference mapping and administrative workflow

The second workbook maps Kode Satker to K/L and short/full satker descriptions.
The code normalises satker codes and merges a short name. Admin functions upload
and replace period data, merge reference records, download data/templates,
identify missing short descriptions, and display a session-only activity log.

## Storage and dependencies

The reference persists uploaded files/templates to GitHub through PyGithub and
loads them at startup through repository API calls. Its listed dependencies are
Streamlit 1.38.0, Pandas 2.2.3, NumPy 2.1.3, Plotly 5.24.1, OpenPyXL 3.1.5 and
PyGithub 2.4.0.

## Reused concepts and improvements

The Lubuk Linggau prototype independently implements: local-only reference
mapping, dense period ranking, indicator distributions, last-two-period decline
alerts, and template checks. Improvements are modular services, data
classification propagation, visible demonstration labels, unit tests, and
strict XLSX validation. It does not use GitHub storage, bundled source data,
or the source's page/credential implementation.

## Technical limitations and security risks observed

- Parsing depends on fixed row/column positions and has no complete schema,
  size, archive, macro, or provenance validation.
- The reference mixes application logic with UI and uses session state as data
  storage, which complicates testing and persistence controls.
- It contains a hard-coded administrative password and client-side page gate;
  neither is production-grade authorization.
- GitHub API persistence broadens the data boundary and requires credentials;
  it is unsuitable for unapproved internal datasets.
- Generic exception handling and debug-oriented messages risk exposing
  operational detail.

These findings are analysis of the reference, not an allegation about the
current official IKPA policy or a security assessment of any deployed system.
