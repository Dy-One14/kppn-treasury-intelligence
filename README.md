# KPPN Treasury Intelligence

A Streamlit-based treasury monitoring and intelligence application for KPPN Lubuk Linggau.

## Modules
1. Executive Dashboard
2. Monitoring APBN
3. IKPA Intelligence
4. Pemantauan Fiskal Regional
5. Treasury Reporting & Publication Center
6. Admin Data

## Data boundaries
- `data/public/`: curated datasets approved for public display. The IKPA workbook for August 2026 is represented at satker and indicator level.
- `data/simulated/`: synthetic APBN and regional fiscal datasets. They must remain visibly labelled SIMULATED.
- `data/internal/`: reserved for restricted data; files are excluded from Git by `.gitignore`.
- The 2022–2025 IKPA workbooks supplied for this integration contain report identity information only and no numeric score table. They are listed in the archive register and are not used to invent historical scores.

## Run locally
```bash
python -m pip install -r requirements.txt
python -m streamlit run prototype/app.py
```

## Admin configuration and GitHub-backed storage
Configure these values in Streamlit Community Cloud → Manage app → Settings → Secrets. For local use, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and replace the placeholders.

```toml
ADMIN_PASSWORD = "replace-with-a-unique-long-password"
GITHUB_TOKEN = "fine-grained-personal-access-token"
GITHUB_REPOSITORY = "Dy-One14/kppn-treasury-intelligence"
GITHUB_DATA_BRANCH = "data"
```

- `ADMIN_PASSWORD` protects the Admin Data page; use a unique password and rotate any credential that has been exposed.
- `GITHUB_TOKEN` must be a fine-grained token restricted to this repository, with **Contents: Read and write** and Metadata read access. Never place the token in source code or commit it.
- Create the `data` branch in GitHub before enabling storage. The app writes normalized IKPA batch records under `ikpa/batches/` and generated report archives under `reports/` on that branch. App code remains on `main`.
- The Streamlit server calls GitHub; the token is not sent to the browser. The repository may remain private while the Streamlit app is public.
- GitHub is used as versioned file storage, not as a transactional database. Keep upload/report JSON payloads below 900 KB per file. For higher write volume or larger archives, reassess the storage design.
- Streamlit Community Cloud local filesystem is not treated as durable storage. If GitHub is not configured or the `data` branch is unavailable, persistent writes are disabled and the page reports the reason.
- Do not upload INTERNAL/RESTRICTED data to a public-facing app. Only upload workbooks explicitly approved for public display.

## Reporting Center
- Generates combined executive reports and module reports for APBN, IKPA, and regional fiscal monitoring.
- XLSX includes all filtered rows in separate sheets plus source metadata; PDF provides a compact table preview (up to 35 rows per table).
- Public export is allowed only when every source is PUBLIC, Validated, and Published. SIMULATED reports are restricted to internal analysis and carry a warning.
- Report history and generated XLSX/PDF files are stored in the private repository's `data` branch when GitHub storage is configured. See [docs/reporting-center.md](docs/reporting-center.md).

## Deployment
- Repository root: `requirements.txt`
- Streamlit entry point: `prototype/app.py`
- Python: 3.13
- Keep repository private if source code should remain restricted. Public app visibility is separate from repository visibility.

## Verification
```bash
python -m pytest -q
python -m compileall -q prototype
```

## Production boundary
The application is not a substitute for approved KPPN operational systems. No SAKTI/SPAN integration is implemented. APBN and regional fiscal modules currently use SIMULATED data; do not describe those figures as actual. Confirm dataset publication authorization and operational security controls with the data owner before public release.

## Current release notes
See [docs/current-release.md](docs/current-release.md) for the implemented baseline, required hosting secrets, and remaining operational gates.
