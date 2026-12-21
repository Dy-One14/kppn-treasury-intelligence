# KTI V2.0 — UI Redesign & QA Notes

## Design direction

- Institutional treasury intelligence: navy, cyan, gold, off-white, and white.
- Consistent typography, spacing, rounded surfaces, restrained shadows, and responsive metric sizing.
- Consistent module introductions and source/classification context.
- Stronger visual hierarchy in the landing page, module launcher, and data-governance area.

## Page changes

- **Beranda:** clearer platform overview, at-a-glance section, module cards with full-width workspace actions, and explicit PUBLIC/SIMULATED boundaries.
- **Executive Dashboard:** concise introduction, KPI layout in 3+2 cards to prevent cramped labels, and clearer data-source context.
- **Monitoring APBN:** dedicated module introduction and explicit simulated-data notice.
- **IKPA Intelligence:** retains its source-based hero and detailed public-data workflow; shared design system is refreshed.
- **Pemantauan Fiskal Regional:** dedicated module introduction and explicit simulated-data notice.
- **Reporting Center:** publication-control introduction and source eligibility context.
- **Admin Data:** existing administration hero and fail-closed access behavior retained.

## Data and QA correction

APBN allocation is stored as a monthly snapshot, while realization is a monthly flow. Summing allocation across months double-counts the budget. The Executive Dashboard therefore compares cumulative realization against the latest selected allocation snapshot.

For the current local sample data, the verified summary is:

- Latest allocation snapshot: Rp36.000.000.000
- Selected cumulative realization: Rp26.520.000.000
- Absorption: 73,67%

These values are **SIMULATED**, not official APBN realization. They are a local consistency check, not a publication claim.

The Executive Dashboard period-filter test now asserts that realization changes when a month is selected, while the allocation snapshot can legitimately remain unchanged. It also expects the two charts currently rendered by the page.

The Admin Data fail-closed test explicitly sets an empty `ADMIN_PASSWORD` environment variable so a developer's local secrets file cannot make the test nondeterministic. The application continues to use Streamlit Secrets when the environment variable is not explicitly set.

## Verification performed in the build workspace

- `python -m compileall -q prototype tests` — passed.
- `pytest tests/test_services.py tests/test_public_ikpa.py tests/test_ikpa_intake.py` — 28 passed, 2 skipped.
- Dataset load and APBN snapshot summary — passed.

The full Streamlit `AppTest` suite was not run in this build workspace because Streamlit is not installed here and network access prevented installing it. Run the full `python -m pytest -q` locally using the project's installed virtual environment before merging.
