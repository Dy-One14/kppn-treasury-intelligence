from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .governance import most_restrictive_classification

ROOT = Path(__file__).resolve().parents[2]
ASSET_DIR = ROOT / "prototype" / "assets"

CYAN = "#00B5E2"
GOLD = "#FAB715"
OFFWHITE = "#FAF9F6"
WHITE = "#FFFFFF"
BLACK = "#000000"
NAVY = "#043989"
PRIMARY_NAVY = NAVY
SECONDARY_BLUE = CYAN
CARD_WHITE = WHITE
TEXT_PRIMARY = "#172B4D"
TEXT_MUTED = "#64748B"
SUCCESS = "#16835D"
WARNING = "#B45309"
DANGER = "#B42318"
CHART_COLORS = [NAVY, CYAN, GOLD, "#5B8CC0", "#16835D", "#64748B", "#B45309"]


def _brand_css() -> str:
    return f"""
    <style>
      :root {{
        --kti-cyan:{CYAN}; --kti-gold:{GOLD}; --kti-offwhite:{OFFWHITE};
        --kti-white:{WHITE}; --kti-black:{BLACK}; --kti-navy:{NAVY};
      }}
      .stApp {{ background:{OFFWHITE}; }}
      [data-testid="stHeader"] {{ background:rgba(250,249,246,.94); }}
      [data-testid="stSidebar"] {{ background:{NAVY}; border-right:1px solid rgba(255,255,255,.12); }}
      [data-testid="stSidebar"] * {{ color:{WHITE}; }}
      [data-testid="stSidebar"] [data-testid="stMetricValue"] {{ color:{WHITE}; }}
      [data-testid="stSidebar"] hr {{ border-color:rgba(255,255,255,.20); margin:.9rem 0; }}
      [data-testid="stSidebar"] [data-testid="stImage"] img {{
        display:block; width:auto!important; max-width:148px!important; max-height:94px!important;
        object-fit:contain; border-radius:10px; margin:.25rem auto .55rem;
        background:rgba(255,255,255,.96); padding:5px;
      }}
      .kti-brand {{ display:flex; align-items:center; gap:.72rem; padding:.2rem 0 .65rem; }}
      .kti-mark {{ flex:0 0 42px; width:42px; height:42px; border-radius:12px;
        display:grid; place-items:center; background:linear-gradient(135deg,{CYAN},{GOLD});
        color:{NAVY}; font-weight:900; font-size:.95rem; box-shadow:0 5px 16px rgba(0,0,0,.15); }}
      .kti-brand-name {{ font-size:.98rem; font-weight:800; line-height:1.16; color:{WHITE}; }}
      .kti-brand-sub {{ font-size:.73rem; opacity:.78; margin-top:.22rem; color:{WHITE}; }}
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
        color:rgba(255,255,255,.82); line-height:1.55;
      }}
      [data-testid="stSidebar"] [data-testid="stNavSection"] {{ padding-top:.2rem; }}
      [data-testid="stSidebar"] [data-testid="stPageLink"] a {{
        border-radius:9px; transition:background .18s ease, transform .18s ease;
      }}
      [data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {{
        background:rgba(255,255,255,.13); transform:translateX(2px);
      }}
      .main .block-container {{ max-width:1580px; padding:1.35rem clamp(1rem,2.2vw,2.25rem) 3.5rem; }}
      h1,h2,h3 {{ color:{NAVY}; letter-spacing:-.03em; }}
      h1 {{ font-weight:850!important; font-size:clamp(1.8rem,3vw,2.55rem)!important; }}
      h2 {{ font-weight:780!important; font-size:1.38rem!important; margin-top:1.15rem!important; }}
      h3 {{ font-weight:740!important; font-size:1.08rem!important; }}
      [data-testid="stSidebar"] {{ box-shadow:5px 0 24px rgba(4,25,65,.08); }}
      [data-testid="stSidebar"] [data-testid="stImage"] img {{ box-shadow:0 8px 22px rgba(0,0,0,.12); }}
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{ font-size:.84rem; }}
      [data-testid="stSidebar"] [data-testid="stPageLink"] a {{ padding:.38rem .55rem; }}
      [data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] {{
        background:rgba(255,255,255,.17); border-left:3px solid {GOLD}; font-weight:750;
      }}
      .kti-hero {{ position:relative; overflow:hidden; border-radius:22px; padding:1.55rem 1.8rem;
        color:{WHITE}; background:linear-gradient(112deg,{NAVY} 0%,#0757A6 54%,{CYAN} 100%);
        box-shadow:0 14px 34px rgba(4,57,137,.15); margin-bottom:1.35rem;
        animation:kti-enter .55s ease-out both; }}
      .kti-hero:after {{ content:""; position:absolute; width:250px; height:250px; right:-95px; top:-135px;
        border:1px solid rgba(255,255,255,.18); border-radius:50%;
        box-shadow:0 0 0 28px rgba(255,255,255,.045),0 0 0 58px rgba(255,255,255,.035); }}
      .kti-eyebrow {{ position:relative; z-index:1; letter-spacing:.13em; text-transform:uppercase;
        font-size:.7rem; font-weight:850; color:{GOLD}; }}
      .kti-hero h1 {{ position:relative; z-index:1; color:{WHITE}; margin:.48rem 0 .42rem;
        font-size:clamp(1.8rem,3.5vw,2.65rem); font-weight:850; }}
      .kti-hero p {{ position:relative; z-index:1; color:rgba(255,255,255,.92); margin:0; max-width:900px; line-height:1.7; }}
      .kti-section {{ border-left:4px solid {GOLD}; padding-left:.8rem; }}
      .kti-page-intro {{ color:{TEXT_MUTED}; margin:-.35rem 0 1.15rem; line-height:1.65; max-width:980px; }}
      .kti-overline {{ color:{TEXT_MUTED}; font-size:.72rem; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }}
      .kti-status {{ display:flex; align-items:center; gap:.6rem; flex-wrap:wrap; padding:.68rem .9rem;
        background:#F0F6FC; border:1px solid #DCE8F4; border-radius:12px; color:{TEXT_PRIMARY}; font-size:.84rem; }}
      .kti-status-dot {{ width:8px; height:8px; border-radius:50%; background:{SUCCESS}; display:inline-block; }}
      .kti-module-title {{ color:{NAVY}; font-weight:800; font-size:1rem; margin-bottom:.35rem; }}
      .kti-module-desc {{ color:{TEXT_MUTED}; font-size:.86rem; line-height:1.55; min-height:3.8rem; }}
      .kti-footnote {{ color:{TEXT_MUTED}; font-size:.78rem; line-height:1.55; }}
      div[data-testid="stMetric"] {{ background:{WHITE}; border:1px solid #E5EAF1;
        border-radius:15px; padding:1rem; box-shadow:0 4px 14px rgba(15,42,78,.035);
        transition:transform .2s ease, box-shadow .2s ease; }}
      div[data-testid="stMetric"]:hover {{ transform:translateY(-2px); box-shadow:0 9px 22px rgba(15,42,78,.08); }}
      div[data-testid="stMetricLabel"] {{ color:{TEXT_MUTED}; font-size:.83rem; }}
      div[data-testid="stMetricValue"] {{ color:{NAVY}; font-weight:850; font-size:clamp(1.05rem,1.45vw,1.58rem); line-height:1.2; overflow-wrap:anywhere; white-space:normal; }}
      div[data-testid="stMetric"] {{ min-width:0; }}
      div[data-testid="stMetricLabel"] p {{ line-height:1.25; }}
      .kti-note,.kti-gold-note {{ line-height:1.65; font-size:.94rem; }}
      .kti-note b,.kti-gold-note b {{ color:{NAVY}; }}
      [data-testid="stImage"] img {{ border-radius:16px; }}
      [data-testid="stPageLink"] a {{ border-radius:9px; }}
      [data-testid="stVerticalBlockBorderWrapper"] {{ border-color:#E3EAF2!important; border-radius:16px!important; box-shadow:0 5px 18px rgba(15,42,78,.025); }}
      [data-testid="stPlotlyChart"] {{ border-radius:12px; }}
      [data-testid="stDataFrame"] {{ box-shadow:0 4px 14px rgba(15,42,78,.025); }}
      [data-testid="stTabs"] [role="tab"] {{ padding:.65rem .9rem; }}
      [data-testid="stAlert"] {{ border-radius:12px; }}
      .stButton>button,.stDownloadButton>button {{ border-radius:10px; font-weight:650;
        transition:transform .16s ease,box-shadow .16s ease,background .16s ease; }}
      .stButton>button:hover,.stDownloadButton>button:hover {{ transform:translateY(-1px); box-shadow:0 6px 16px rgba(4,57,137,.12); }}
      .stButton>button[kind="primary"] {{ background:{NAVY}; border-color:{NAVY}; }}
      .stButton>button[kind="primary"]:hover {{ background:{CYAN}; border-color:{CYAN}; color:{NAVY}; }}
      [data-testid="stDataFrame"] {{ border-radius:12px; overflow:hidden; border:1px solid #E5EAF1; }}
      .kti-note {{ background:#E8F8FC; border-left:4px solid {CYAN}; border-radius:9px; padding:.8rem 1rem; }}
      .kti-gold-note {{ background:#FFF6DD; border-left:4px solid {GOLD}; border-radius:9px; padding:.8rem 1rem; }}
      div[data-testid="stTabs"] button {{ font-weight:650; }}
      @keyframes kti-enter {{ from {{ opacity:0; transform:translateY(9px); }} to {{ opacity:1; transform:translateY(0); }} }}
      @media (prefers-reduced-motion:reduce) {{
        *,*::before,*::after {{ animation:none!important; transition:none!important; scroll-behavior:auto!important; }}
      }}
      @media (max-width:700px) {{
        .main .block-container {{ padding-left:1rem; padding-right:1rem; }}
        .kti-hero {{ padding:1.15rem; border-radius:16px; }}
        .kti-brand-name {{ font-size:.9rem; }}
        div[data-testid="stMetricValue"] {{ font-size:1.12rem; }}
      }}
    </style>
    """


def configure_page(title: str, data_classification: str | None = None) -> None:
    st.set_page_config(
        page_title=f"KPPN Treasury Intelligence | {title}",
        page_icon="🏛️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(_brand_css(), unsafe_allow_html=True)
    with st.sidebar:
        st.markdown(
            '<div class="kti-brand"><div class="kti-mark">KTI</div><div>'
            '<div class="kti-brand-name">KPPN Treasury<br>Intelligence</div>'
            '<div class="kti-brand-sub">KPPN Lubuk Linggau</div></div></div>',
            unsafe_allow_html=True,
        )
        logo_path = ASSET_DIR / "logo-kppn-lubuk-linggau.webp"
        if logo_path.exists():
            st.image(str(logo_path), width=148)
        st.caption("Integrated Treasury Monitoring & Intelligence")
        st.divider()
        st.caption("Data ditampilkan sesuai sumber dan klasifikasi masing-masing.")
        if data_classification:
            color = {"PUBLIC": "blue", "SIMULATED": "orange", "INTERNAL": "red"}.get(data_classification, "gray")
            st.badge(f"DATA {data_classification}", color=color)
    st.title(title)


def render_page_intro(eyebrow: str, description: str, *, source: str | None = None) -> None:
    """Render a consistent compact introduction for operational module pages."""
    st.markdown(f'<div class="kti-overline">{eyebrow}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="kti-page-intro">{description}</div>', unsafe_allow_html=True)
    if source:
        st.markdown(
            f'<div class="kti-status"><span class="kti-status-dot"></span><b>Sumber data</b> {source}</div>',
            unsafe_allow_html=True,
        )


def render_hero(title: str, subtitle: str, eyebrow: str = "TREASURY INTELLIGENCE") -> None:
    st.markdown(
        f'<section class="kti-hero"><div class="kti-eyebrow">{eyebrow}</div>'
        f'<h1>{title}</h1><p>{subtitle}</p></section>',
        unsafe_allow_html=True,
    )


def format_rupiah(value: float | None) -> str:
    if value is None or pd.isna(value):
        return "Tidak tersedia"
    absolute = abs(float(value))
    if absolute >= 1_000_000_000:
        number, unit = float(value) / 1_000_000_000, "miliar"
    elif absolute >= 1_000_000:
        number, unit = float(value) / 1_000_000, "juta"
    else:
        return f"Rp{float(value):,.0f}".replace(",", ".")
    return f"Rp{number:,.2f} {unit}".replace(",", "X").replace(".", ",").replace("X", ".")


def format_percentage(value: float | None, precision: int = 2) -> str:
    return "Tidak tersedia" if value is None or pd.isna(value) else f"{value:.{precision}f}%".replace(".", ",")


def render_kpi_grid(metrics: Iterable[tuple[str, str]]) -> None:
    metrics = list(metrics)
    cols = st.columns(min(4, max(1, len(metrics))))
    for index, (label, value) in enumerate(metrics):
        with cols[index % len(cols)]:
            st.metric(label, value, border=True)


def classification_badge(frame: pd.DataFrame) -> None:
    if frame.empty or "data_classification" not in frame:
        st.caption("Klasifikasi hasil: tidak tersedia")
        return
    classification = most_restrictive_classification(frame["data_classification"].dropna())
    badge_color = {"PUBLIC": "blue", "SIMULATED": "orange", "INTERNAL": "red"}[classification]
    st.badge(f"Klasifikasi data: {classification}", icon=":material/verified_user:", color=badge_color)


def common_filters(data: dict[str, pd.DataFrame], key: str) -> tuple[list[str], list[str], list[str]]:
    available = [frame for frame in (data["apbn"], data["ikpa"], data["fiscal"]) if not frame.empty]
    if not available:
        st.sidebar.warning("Tidak ada dataset yang tersedia untuk klasifikasi yang diizinkan.")
        return [], [], []
    combined = pd.concat(available, ignore_index=True)
    with st.sidebar:
        st.subheader("Filter data", divider="gray")
        periods_all = sorted(combined["period"].dropna().astype(str).unique())
        regions_all = sorted(combined["region"].dropna().astype(str).unique())
        classes_all = sorted(combined["data_classification"].dropna().astype(str).unique())
        periods = st.multiselect("Periode", periods_all, default=periods_all, key=f"period-{key}")
        regions = st.multiselect("Wilayah", regions_all, default=regions_all, key=f"region-{key}")
        classifications = st.multiselect("Klasifikasi", classes_all, default=classes_all, key=f"class-{key}")
    return periods, regions, classifications


def metadata_expander(metadata: pd.DataFrame, dataset_ids: list[str]) -> None:
    with st.expander("Transparansi sumber dan metadata", icon=":material/source:"):
        subset = metadata[metadata["dataset_id"].isin(dataset_ids)]
        if subset.empty:
            st.info("Metadata sumber belum tersedia untuk filter ini.")
        else:
            st.dataframe(subset, width="stretch", hide_index=True)


def style_plotly_figure(
    figure: go.Figure,
    *,
    title: str,
    x_title: str | None = None,
    y_title: str | None = None,
    currency_axis: bool = False,
) -> go.Figure:
    figure.update_layout(
        template="plotly_white",
        title={"text": title, "font": {"color": NAVY, "size": 18}},
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font={"color": TEXT_PRIMARY, "family": "Arial, sans-serif", "size": 13},
        colorway=CHART_COLORS,
        legend={"title": {"text": None}, "orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "left", "x": 0},
        margin={"l": 56, "r": 24, "t": 74, "b": 56},
        hoverlabel={"bgcolor": NAVY, "font": {"color": WHITE}},
    )
    figure.update_xaxes(title=x_title, showgrid=False, linecolor="#CBD5E1", tickfont={"color": TEXT_MUTED})
    figure.update_yaxes(title=y_title, gridcolor="#E2E8F0", zerolinecolor="#CBD5E1",
                        tickfont={"color": TEXT_MUTED}, tickprefix="Rp" if currency_axis else None,
                        tickformat=",.0f" if currency_axis else None)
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
