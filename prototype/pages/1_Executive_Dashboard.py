import plotly.express as px
import streamlit as st

from kppn_treasury.services import filter_frame, ikpa_summary, load_prototype_data, summarize_apbn
from kppn_treasury.ui import (
    chart_config,
    classification_badge,
    common_filters,
    configure_page,
    currency_column,
    format_percentage,
    format_rupiah,
    metadata_expander,
    render_kpi_grid,
    style_plotly_figure,
)

configure_page("Executive Dashboard")
data = load_prototype_data()
periods, regions, classifications = common_filters(data, "exec")
apbn = filter_frame(data["apbn"], periods, regions, classifications)
ikpa = filter_frame(data["ikpa"], periods, regions, classifications)
fiscal = filter_frame(data["fiscal"], periods, regions, classifications)
summary = summarize_apbn(apbn)
ikpa_mean = ikpa["score"].mean() if not ikpa.empty else None
tkd = fiscal.loc[fiscal["component"] == "TKD", "amount"].sum() if not fiscal.empty else None
render_kpi_grid(
    [
        ("Total pagu", format_rupiah(summary["allocation"])),
        ("Realisasi", format_rupiah(summary["realization"])),
        ("Realisasi (%)", format_percentage(summary["realization_pct"])),
        ("Rerata IKPA ilustratif", "Tidak tersedia" if ikpa_mean is None else f"{ikpa_mean:.1f}"),
        ("TKD terpantau (ilustratif)", format_rupiah(float(tkd)) if tkd is not None else "Tidak tersedia"),
    ]
)
classification_badge(apbn)
if apbn.empty:
    st.warning("Tidak ada observasi untuk filter yang dipilih.")
else:
    monthly = apbn.groupby("period", as_index=False)[["allocation", "realization"]].sum().rename(columns={"allocation": "Pagu", "realization": "Realisasi"})
    chart = px.line(monthly, x="period", y=["Pagu", "Realisasi"], markers=True)
    chart.update_traces(hovertemplate="<b>%{fullData.name}</b><br>Periode: %{x}<br>Nilai: Rp%{y:,.0f}<extra></extra>")
    with st.container(border=True):
        st.subheader("Tren pagu dan realisasi", icon=":material/show_chart:")
        st.caption("Satuan: rupiah (Rp) · data simulasi")
        st.plotly_chart(
            style_plotly_figure(chart, title="Pagu dan realisasi bulanan", x_title="Periode", y_title="Nilai (Rp)", currency_axis=True),
            width="stretch",
            theme=None,
            config=chart_config(),
            alt="Pagu dan realisasi bulanan; realisasi tetap lebih rendah dari pagu pada seluruh periode simulasi.",
        )
    regional = apbn.groupby("region", as_index=False)[["allocation", "realization"]].sum().rename(columns={"region": "Wilayah", "allocation": "Pagu", "realization": "Realisasi"})
    with st.container(border=True):
        st.subheader("Ringkasan regional", icon=":material/location_city:")
        st.dataframe(
            regional,
            width="stretch",
            hide_index=True,
            column_config={"Pagu": currency_column("Pagu"), "Realisasi": currency_column("Realisasi")},
            alt="Ringkasan pagu dan realisasi simulasi untuk tiga wilayah kerja.",
        )
metadata_expander(data["metadata"], list(set(apbn["dataset_id"]) | set(ikpa["dataset_id"]) | set(fiscal["dataset_id"])))
