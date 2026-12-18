# KPPN Treasury Intelligence

Streamlit application for treasury monitoring and intelligence.

Run locally:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run prototype/app.py
```

The app includes Executive Dashboard, Monitoring APBN, IKPA Intelligence, Pemantauan Fiskal Regional, Reporting Center, and Admin Data.

Data boundaries:
- Public IKPA: curated KPPN Lubuk Linggau data for August 2026.
- Simulated APBN and regional fiscal data: visibly labelled SIMULATED.
- 2022–2025 IKPA archives: no numeric score tables were present in supplied files.

Admin:
- Configure `ADMIN_PASSWORD` in Streamlit Secrets.
- Configure `GITHUB_TOKEN`, `GITHUB_REPOSITORY`, and `GITHUB_DATA_BRANCH` for persistent storage on the private GitHub data branch.
- Without GitHub storage configuration, Admin can validate and preview workbooks but cannot persist uploads.
- Never commit Streamlit Secrets or operational/internal datasets.

See `docs/admin-data-operations.md` for details.
