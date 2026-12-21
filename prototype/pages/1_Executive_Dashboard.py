from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from kppn_treasury.services import (
    filter_frame,
    load_prototype_data,
    summarize_apbn_snapshot,
)
from kppn_treasury.ui import (
    chart_config,
    classification_badge,
    common_filters,
    configure_page,
    currency_column,
    format_percentage,
    format_rupiah,
    metadata_expander,
    percentage_column,
    render_page_intro,
    style_plotly_figure,
)

ROOT = Path(__file__).resolve().parents[2]
IKPA_PATH = ROOT / "data" / "public" / "ikpa_satker_2026.csv"

configure_page("Executive Dashboard")
render_page_intro("EXECUTIVE TREASURY OVERVIEW", "Ringkasan posisi anggaran, kinerja pelaksanaan, dan indikator fiskal untuk membantu pimpinan membaca kondisi secara cepat.", source="IKPA: PUBLIC · APBN dan TKD: SIMULATED")
data = load_prototype_data(include_classifications=["PUBLIC", "SIMULATED"])
periods, regions, classifications = common_filters(data, "exec")

apbn = filter_frame(data["apbn"], periods, regions, classifications)
ikpa_observations = filter_frame(data["ikpa"], periods, regions, classifications)
fiscal = filter_frame(data["fiscal"], periods, regions, classifications)

# The APBN dataset stores allocation as a monthly snapshot and realization as
# monthly flows. Use the latest selected allocation snapshot, not the sum of
# repeated monthly allocation values.
summary = summarize_apbn_snapshot(apbn)
latest_period = str(apbn["period"].astype(str).max()) if not apbn.empty else None

ikpa_satker = (
    pd.read_csv(IKPA_PATH, dtype={"kode_satker": str})
    if IKPA_PATH.exists()
    else pd.DataFrame()
)
if not ikpa_satker.empty:
    if periods:
        ikpa_satker = ikpa_satker[ikpa_satker["period"].isin(periods)]
    else:
        ikpa_satker = ikpa_satker.iloc[0:0]
    if "PUBLIC" not in classifications:
        ikpa_satker = ikpa_satker.iloc[0:0]

# The public IKPA source is published at KPPN-wide coverage. The simulated
# APBN region filter cannot be safely mapped to individual public satker rows.
ikpa_mean = (
    float(ikpa_satker["nilai_akhir"].mean())
    if not ikpa_satker.empty and "nilai_akhir" in ikpa_satker
    else None
)
ikpa_satker_count = (
    int(ikpa_satker["kode_satker"].nunique())
    if not ikpa_satker.empty and "kode_satker" in ikpa_satker
    else 0
)
tkd = (
    float(fiscal.loc[fiscal["component"] == "TKD", "amount"].sum())
    if not fiscal.empty
    else None
)

# --- Executive KPI strip ---------------------------------------------------------
st.caption(
    f"Periode APBN terakhir yang dipilih: {latest_period or 'Tidak tersedia'} · "
    "IKPA menggunakan data publik · APBN/TKD menggunakan data simulasi."
)
kpis = [
    ("Total pagu", format_rupiah(summary["allocation"])),
    ("Realisasi", format_rupiah(summary["realization"])),
    ("Serapan anggaran", format_percentage(summary["realization_pct"])),
    (
        "Rata-rata IKPA · publik",
        "Tidak tersedia" if ikpa_mean is None else f"{ikpa_mean:.2f}".replace(".", ","),
    ),
    ("TKD terpantau · simulasi", format_rupiah(tkd)),
]
kpi_row_one = st.columns(3, gap="medium")
kpi_row_two = st.columns(2, gap="medium")
for column, (label, value) in zip(kpi_row_one + kpi_row_two, kpis):
    with column:
        st.metric(label, value, border=True)

st.caption(
    f"IKPA publik: {ikpa_satker_count:,} satker · "
    f"Observasi IKPA terfilter: {len(ikpa_observations):,} · "
    "Nilai IKPA diambil dari workbook sumber dan tidak dihitung ulang."
)

# --- Executive insight -----------------------------------------------------------
st.subheader("Executive highlights", divider="gray")
highlight_left, highlight_right = st.columns(2, gap="medium")
with highlight_left:
    if summary["realization_pct"] is None:
        st.info("Serapan anggaran belum dapat dihitung karena pagu atau realisasi tidak tersedia.")
    else:
        st.markdown(
            f'<div class="kti-note"><b>Posisi penyerapan anggaran</b><br>'
            f'{format_percentage(summary["realization_pct"])} dari pagu pada periode '
            f'{latest_period or "terpilih"}. Nilai ini dihitung dari total realisasi '
            'periode terpilih dibagi pagu pada snapshot periode terakhir.</div>',
            unsafe_allow_html=True,
        )
with highlight_right:
    if ikpa_mean is None:
        st.info("Dataset IKPA publik belum tersedia untuk periode yang dipilih.")
    else:
        st.markdown(
            f'<div class="kti-gold-note"><b>Kinerja IKPA publik</b><br>'
            f'Rata-rata nilai akhir {ikpa_mean:.2f}'.replace(".", ",")
            + f' dari {ikpa_satker_count:,} satker pada periode data yang tersedia.</div>',
            unsafe_allow_html=True,
        )

# --- Budget execution trend -------------------------------------------------------
st.subheader("Monitoring APBN · data simulasi", divider="gray")
classification_badge(apbn)
if apbn.empty:
    st.warning("Tidak ada observasi APBN untuk kombinasi filter yang dipilih.")
else:
    monthly = (
        apbn.groupby("period", as_index=False)
        .agg(realization=("realization", "sum"), allocation=("allocation", "sum"))
        .sort_values("period")
    )
    monthly["cumulative_realization"] = monthly["realization"].cumsum()
    monthly["cumulative_absorption_pct"] = (
        monthly["cumulative_realization"] / monthly["allocation"].replace(0, pd.NA) * 100
    )

    trend_left, trend_right = st.columns([1.4, 1], gap="medium")
    with trend_left:
        with st.container(border=True):
            st.markdown("**Realisasi bulanan**")
            st.caption("Arus realisasi per bulan · rupiah (Rp)")
            monthly_chart = px.bar(
                monthly,
                x="period",
                y="realization",
                labels={"period": "Periode", "realization": "Realisasi"},
            )
            monthly_chart.update_traces(
                marker_color="#00B5E2",
                hovertemplate="Periode: %{x}<br>Realisasi: Rp%{y:,.0f}<extra></extra>",
            )
            st.plotly_chart(
                style_plotly_figure(
                    monthly_chart,
                    title="Realisasi APBN per bulan",
                    x_title="Periode",
                    y_title="Realisasi (Rp)",
                    currency_axis=True,
                ),
                width="stretch",
                theme=None,
                config=chart_config(),
                alt="Grafik realisasi APBN simulasi per bulan.",
            )
    with trend_right:
        with st.container(border=True):
            st.markdown("**Akumulasi penyerapan**")
            st.caption("Realisasi kumulatif dibanding pagu snapshot · persen")
            absorption_chart = px.line(
                monthly,
                x="period",
                y="cumulative_absorption_pct",
                markers=True,
                labels={"period": "Periode", "cumulative_absorption_pct": "Serapan (%)"},
            )
            absorption_chart.update_traces(
                line_color="#043989",
                marker_color="#00B5E2",
                hovertemplate="Periode: %{x}<br>Serapan kumulatif: %{y:.2f}%<extra></extra>",
            )
            absorption_chart.update_yaxes(ticksuffix="%", rangemode="tozero")
            st.plotly_chart(
                style_plotly_figure(
                    absorption_chart,
                    title="Perkembangan serapan kumulatif",
                    x_title="Periode",
                    y_title="Serapan (%)",
                ),
                width="stretch",
                theme=None,
                config=chart_config(),
                alt="Grafik perkembangan persentase realisasi kumulatif terhadap pagu snapshot.",
            )

    # Regional pagu is a latest-period snapshot; realization is summed over
    # the selected monthly flows.
    latest_rows = apbn[apbn["period"].astype(str) == latest_period]
    regional_allocation = latest_rows.groupby("region")["allocation"].sum()
    regional_realization = apbn.groupby("region")["realization"].sum()
    regional = pd.concat(
        [regional_allocation.rename("allocation"), regional_realization.rename("realization")],
        axis=1,
    ).fillna(0).reset_index()
    regional["remaining"] = regional["allocation"] - regional["realization"]
    regional["realization_pct"] = regional.apply(
        lambda row: (
            row["realization"] / row["allocation"] * 100
            if row["allocation"] > 0
            else pd.NA
        ),
        axis=1,
    )
    regional = regional.rename(
        columns={
            "region": "Wilayah",
            "allocation": "Pagu",
            "realization": "Realisasi kumulatif",
            "remaining": "Sisa pagu",
            "realization_pct": "Serapan (%)",
        }
    ).sort_values("Serapan (%)", ascending=False, na_position="last")

    with st.container(border=True):
        st.markdown("**Perbandingan kinerja wilayah**")
        st.caption(
            f"Pagu menggunakan snapshot {latest_period}; realisasi merupakan akumulasi "
            "arus bulanan pada periode terpilih."
        )
        st.dataframe(
            regional,
            width="stretch",
            hide_index=True,
            column_config={
                "Pagu": currency_column("Pagu"),
                "Realisasi kumulatif": currency_column("Realisasi kumulatif"),
                "Sisa pagu": currency_column("Sisa pagu"),
                "Serapan (%)": percentage_column("Serapan (%)"),
            },
            alt="Perbandingan pagu snapshot, realisasi kumulatif, sisa pagu, dan serapan menurut wilayah.",
        )

# --- IKPA public summary ----------------------------------------------------------
st.subheader("IKPA KPPN Lubuk Linggau · data publik", divider="gray")
if ikpa_satker.empty:
    st.info("Dataset IKPA publik belum tersedia untuk periode yang dipilih.")
else:
    c1, c2, c3 = st.columns(3)
    c1.metric("Periode data", str(ikpa_satker["period"].max()))
    c2.metric("Satker terpantau", f"{ikpa_satker_count:,}")
    c3.metric("Rata-rata Nilai Akhir", f"{ikpa_mean:.2f}".replace(".", ","))
    st.caption(
        "Nilai Akhir diambil dari workbook sumber dan tidak dihitung ulang. "
        "Rincian indikator dan satker tersedia pada halaman IKPA Intelligence."
    )

# --- Provenance ------------------------------------------------------------------
dataset_ids = set()
for frame in (apbn, ikpa_observations, fiscal):
    if not frame.empty and "dataset_id" in frame:
        dataset_ids.update(frame["dataset_id"].dropna().astype(str).unique())
metadata_expander(data["metadata"], sorted(dataset_ids))
