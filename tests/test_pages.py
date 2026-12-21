from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PROTOTYPE_DIR = Path(__file__).resolve().parents[1] / "prototype"
if str(PROTOTYPE_DIR) not in sys.path:
    sys.path.insert(0, str(PROTOTYPE_DIR))


@pytest.mark.parametrize(
    ("filename", "minimum_charts"),
    [
        ("1_Executive_Dashboard.py", 1),
        ("2_Monitoring_APBN.py", 2),
        ("3_IKPA_Intelligence.py", 2),
        ("4_Pemantauan_Fiskal_Regional.py", 3),
        ("5_Reporting_Center.py", 0),
        ("6_Admin_Data.py", 0),
    ],
)
def test_all_module_pages_render_without_exception(filename: str, minimum_charts: int) -> None:
    app = AppTest.from_file(PROTOTYPE_DIR / "pages" / filename).run(timeout=30)
    assert not app.exception
    assert len(app.get("plotly_chart")) >= minimum_charts


@pytest.mark.parametrize(
    "filename",
    [
        "1_Executive_Dashboard.py",
        "2_Monitoring_APBN.py",
        "3_IKPA_Intelligence.py",
        "4_Pemantauan_Fiskal_Regional.py",
    ],
)
def test_plotly_charts_use_explicit_light_indonesian_layout(filename: str) -> None:
    """Protect the visual system from a dark/default Plotly regression."""
    app = AppTest.from_file(PROTOTYPE_DIR / "pages" / filename).run(timeout=30)
    assert not app.exception

    for chart in app.get("plotly_chart"):
        layout = json.loads(chart.proto.spec)["layout"]
        assert layout["paper_bgcolor"] == "#FFFFFF"
        assert layout["plot_bgcolor"] == "#FFFFFF"
        assert layout["font"]["color"] == "#172B4D"
        assert layout["title"]["text"]


def test_filters_can_produce_a_safe_empty_state() -> None:
    app = AppTest.from_file(PROTOTYPE_DIR / "pages" / "2_Monitoring_APBN.py").run(timeout=30)
    app.multiselect[2].set_value([]).run(timeout=30)
    assert not app.exception
    assert any("Tidak ada data" in warning.value for warning in app.warning)


def test_executive_period_filter_updates_realization_and_charts() -> None:
    app = AppTest.from_file(PROTOTYPE_DIR / "pages" / "1_Executive_Dashboard.py").run(timeout=30)
    all_periods_realization = app.metric[1].value
    all_periods_allocation = app.metric[0].value
    app.multiselect[0].set_value(["2026-06"]).run(timeout=30)
    assert not app.exception
    # Allocation is a point-in-time budget snapshot and should remain constant;
    # realization is a monthly flow and must respond to the period filter.
    assert app.metric[0].value == all_periods_allocation
    assert app.metric[1].value != all_periods_realization
    assert len(app.get("plotly_chart")) == 2


def test_executive_kpis_use_compact_rupiah_format() -> None:
    from kppn_treasury.services import load_prototype_data, summarize_apbn_snapshot
    from kppn_treasury.ui import format_rupiah

    app = AppTest.from_file(
        PROTOTYPE_DIR / "pages" / "1_Executive_Dashboard.py"
    ).run(timeout=30)

    data = load_prototype_data(
        include_classifications=["PUBLIC", "SIMULATED"]
    )
    summary = summarize_apbn_snapshot(data["apbn"])

    assert not app.exception
    assert app.metric[0].value == format_rupiah(summary["allocation"])
    assert app.metric[1].value == format_rupiah(summary["realization"])


def test_reporting_center_renders_all_report_modules_and_history() -> None:
    app = AppTest.from_file(PROTOTYPE_DIR / "pages" / "5_Reporting_Center.py").run(timeout=30)
    assert not app.exception
    assert len(app.selectbox) >= 1
    assert any("SIMULATED" in warning.value for warning in app.warning)


def test_reporting_public_mode_rejects_mixed_simulated_data() -> None:
    app = AppTest.from_file(PROTOTYPE_DIR / "pages" / "5_Reporting_Center.py").run(timeout=30)
    app.radio[0].set_value("Publikasi publik").run(timeout=30)
    assert not app.exception
    assert any("Ekspor publik ditolak" in error.value for error in app.error)


def test_admin_page_fails_closed_when_password_secret_is_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    # Explicit empty environment value overrides any developer-local secrets file.
    monkeypatch.setenv("ADMIN_PASSWORD", "")
    app = AppTest.from_file(PROTOTYPE_DIR / "pages" / "6_Admin_Data.py").run(timeout=30)
    assert not app.exception
    assert any("ADMIN_PASSWORD belum dikonfigurasi" in error.value for error in app.error)


def test_executive_budget_uses_latest_allocation_snapshot_not_monthly_sum() -> None:
    from kppn_treasury.services import load_prototype_data, summarize_apbn_snapshot

    data = load_prototype_data(include_classifications=["SIMULATED"])
    summary = summarize_apbn_snapshot(data["apbn"])

    latest_period = data["apbn"]["period"].astype(str).max()
    latest_pagu = data["apbn"].loc[
        data["apbn"]["period"].astype(str) == latest_period, "allocation"
    ].sum()
    cumulative_realization = data["apbn"]["realization"].sum()

    assert summary["allocation"] == float(latest_pagu)
    assert summary["realization"] == float(cumulative_realization)
    assert summary["realization_pct"] == pytest.approx(
        cumulative_realization / latest_pagu * 100
    )
