# KPPN Treasury Intelligence — Streamlit Prototype v0.1

A local, non-production demonstration for KPPN Lubuk Linggau. It implements the
five proposed MVP screens: Executive Dashboard, Monitoring APBN, IKPA
Intelligence, Pemantauan Fiskal Regional, and Reporting Center.

## Run locally

Use Python 3.11+ in a virtual environment, then install dependencies and start
the multipage app from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run prototype/app.py
```

Run tests with `pytest -q`. The default data is synthetic and clearly marked
`SIMULATED` in the interface and exports. The prototype does not access SAKTI,
SPAN, a production database, or any external operational service.

For an approved public-data-only demonstration, package only `data/public/` and
set `KPPN_ALLOWED_CLASSIFICATIONS=PUBLIC` before starting Streamlit. The
default is `SIMULATED`; never set this variable to `INTERNAL` on a public host.

## Design boundary

This is an approved-exception proof of concept requested as Streamlit. It does
not replace the documented production architecture, which remains subject to
the pending ADRs, hosting evidence, server-side authorization, and data-owner
approval. A Streamlit filter or selector is not a production security control.
