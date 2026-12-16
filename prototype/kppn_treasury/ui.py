from __future__ import annotations

from collections.abc import Iterable

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .governance import most_restrictive_classification

PRIMARY_NAVY = "#142D46"
SECONDARY_BLUE = "#1769AA"
CARD_WHITE = "#FFFFFF"
TEXT_PRIMARY = "#24364B"
TEXT_MUTED = "#64748B"
GOLD = "#D5A52B"
SUCCESS = "#16835D"
WARNING = "#C44747"
CHART_COLORS = [SECONDARY_BLUE, SUCCESS, GOLD, TEXT_MUTED, WARNING, "#5B8CC0"]


def configure_page(title: str) -> None:
    """Configure consistent native Streamlit chrome without fragile CSS overrides."""
    st.set_page_config(
        page_title=f"KPPN Treasury Intelligence | {title}",
        page_icon=":material/account_balance:",
        layout="wide",
    )
    st.sidebar.title("KPPN Treasury Intelligence")
    st.sidebar.caption("KPPN Lubuk Linggau · Prototype v0.2")
    st.sidebar.badge("DATA SIMULATED", icon=":material/science:", color="orange")
    st.sidebar.caption("Nilai sintetis untuk demonstrasi; bukan data resmi atau sistem produksi.")
    st.warning(
        "Nilai pada prototype ini bersifat sintetis dan tidak merepresentasikan kinerja resmi KPPN atau pemerintah daerah.",
        icon=":material/info:",
    )
    st.title(title)


def format_rupiah(value: float | None) -> str:
    """Format KPI in billions/millions; detailed tables retain full rupiah values."""
    if value is None or pd.isna(value):
        return "Tidak tersedia"
    absolute = abs(float(value))
    if absolute >= 1_000_000_000:
        return f"Rp{float(value) / 1_000_000_000:,.2f} miliar".replace(",", "X").replace(".", ",").replace("X", ".")
    if absolute >= 1_000_000:
        return f"Rp{float(value) / 1_000_000:,.2f} juta".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"Rp{float(value):,.0f}".replace(",", ".")


def format_percentage(value: float | None, precision: int = 2) -> str:
    return "Tidak tersedia" if value is None or pd.isna(value) else f"{value:.{precision}f}%".replace(".", ",")


def render_kpi_grid(metrics: Iterable[tuple[str, str]]) -> None:
    """Render responsive native metric cards with equal visual treatment."""
    with st.grid("auto", min_column_width=190, gap="small"):
        for label, value in metrics:
            st.metric(label, value, border=True, height="stretch")


def classification_badge(frame: pd.DataFrame) -> None:
    if frame.empty:
        st.caption("Klasifikasi hasil: tidak tersedia")
        return
    classification = most_restrictive_classification(frame["data_classification"].dropna())
    badge_color = {"PUBLIC": "blue", "SIMULATED": "orange", "INTERNAL": "red"}[classification]
    st.badge(f"Klasifikasi hasil: {classification}", icon=":material/verified_user:", color=badge_color)
    st.caption("Klasifikasi mengikuti sumber paling ketat. Semua nilai demonstrasi tetap diberi penanda prototype.")


def common_filters(data: dict[str, pd.DataFrame], key: str) -> tuple[list[str], list[str], list[str]]:
    available = [frame for frame in (data["apbn"], data["ikpa"], data["fiscal"]) if not frame.empty]
    if not available:
        st.sidebar.warning("Tidak ada dataset yang tersedia untuk klasifikasi yang diizinkan.", icon=":material/warning:")
        return [], [], []
    combined = pd.concat(available, ignore_index=True)
    with st.sidebar:
        st.subheader("Filter data", icon=":material/tune:")
        periods = st.multiselect("Periode", sorted(combined["period"].dropna().unique()), default=sorted(combined["period"].dropna().unique()), key=f"period-{key}", placeholder="Pilih periode")
        regions = st.multiselect("Wilayah", sorted(combined["region"].dropna().unique()), default=sorted(combined["region"].dropna().unique()), key=f"region-{key}", placeholder="Pilih wilayah")
        classifications = st.multiselect("Klasifikasi data", sorted(combined["data_classification"].dropna().unique()), default=sorted(combined["data_classification"].dropna().unique()), key=f"class-{key}", placeholder="Pilih klasifikasi")
    return periods, regions, classifications


def metadata_expander(metadata: pd.DataFrame, dataset_ids: list[str]) -> None:
    with st.expander("Transparansi sumber dan metadata", icon=":material/source:"):
        subset = metadata[metadata["dataset_id"].isin(dataset_ids)]
        st.dataframe(
            subset,
            width="stretch",
            hide_index=True,
            alt="Metadata sumber, periode, pemilik, validasi, dan klasifikasi untuk dataset yang ditampilkan.",
        )


def style_plotly_figure(
    figure: go.Figure,
    *,
    title: str,
    x_title: str | None = None,
    y_title: str | None = None,
    currency_axis: bool = False,
) -> go.Figure:
    """Apply an explicit light Plotly layout independent of browser appearance."""
    figure.update_layout(
        template="plotly_white",
        title={"text": title, "font": {"color": PRIMARY_NAVY, "size": 18}},
        paper_bgcolor=CARD_WHITE,
        plot_bgcolor=CARD_WHITE,
        font={"color": TEXT_PRIMARY, "family": "Arial, sans-serif", "size": 13},
        colorway=CHART_COLORS,
        legend={"title": {"text": None}, "orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "left", "x": 0},
        margin={"l": 56, "r": 24, "t": 74, "b": 56},
        hoverlabel={"bgcolor": PRIMARY_NAVY, "font": {"color": CARD_WHITE}},
    )
    figure.update_xaxes(title=x_title, showgrid=False, linecolor="#CBD5E1", tickfont={"color": TEXT_MUTED})
    figure.update_yaxes(
        title=y_title,
        gridcolor="#E2E8F0",
        zerolinecolor="#CBD5E1",
        tickfont={"color": TEXT_MUTED},
        tickprefix="Rp" if currency_axis else None,
        tickformat=",.0f" if currency_axis else None,
    )
    for index, trace in enumerate(figure.data):
        color = CHART_COLORS[index % len(CHART_COLORS)]
        if trace.type == "pie":
            trace.update(marker={"colors": CHART_COLORS})
        else:
            trace.update(marker_color=color)
            if trace.type in {"scatter", "scattergl"}:
                trace.update(line_color=color)
    return figure


def chart_config() -> dict[str, object]:
    return {"displayModeBar": False, "scrollZoom": False}


def currency_column(label: str) -> st.column_config.NumberColumn:
    return st.column_config.NumberColumn(label, format="Rp %.0f")


def percentage_column(label: str) -> st.column_config.NumberColumn:
    return st.column_config.NumberColumn(label, format="%.2f%%")
