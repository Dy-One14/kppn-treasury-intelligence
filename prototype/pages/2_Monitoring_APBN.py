import plotly.express as px
import streamlit as st

from kppn_treasury.services import aggregate_regions, filter_frame, load_prototype_data, summarize_apbn
from kppn_treasury.ui import (
    chart_config,
    classification_badge,
    common_filters,
    configure_page,
    render_page_intro,
    currency_column,
    format_percentage,
    format_rupiah,
    metadata_expander,
    percentage_column,
    render_kpi_grid,
    style_plotly_figure,
)

configure_page("Monitoring APBN")
render_page_intro("BUDGET EXECUTION MONITORING", "Pantau pagu, realisasi, sisa anggaran, dan perubahan penyerapan berdasarkan periode serta wilayah yang dipilih.", source="Dataset APBN simulasi · bukan realisasi resmi.")
data = load_prototype_data()
periods, regions, classifications = common_filters(data, "apbn")
apbn = filter_frame(data["apbn"], periods, regions, classifications)
summary = summarize_apbn(apbn)
render_kpi_grid(
    [
        ("Pagu", format_rupiah(summary["allocation"])),
        ("Realisasi", format_rupiah(summary["realization"])),
        ("Sisa anggaran", format_rupiah(summary["remaining"])),
        ("Realisasi (%)", format_percentage(summary["realization_pct"])),
    ]
)
classification_badge(apbn)
st.caption("Rumus: Realisasi (%) = Realisasi / Pagu × 100. Pagu nol atau tidak tersedia menghasilkan nilai tidak tersedia.")

if not apbn.empty:
    by_class = apbn.groupby("spending_classification", as_index=False)[["allocation", "realization"]].sum().rename(
        columns={"spending_classification": "Klasifikasi belanja", "allocation": "Pagu", "realization": "Realisasi"}
    )
    comparison_chart = px.bar(by_class, x="Klasifikasi belanja", y=["Pagu", "Realisasi"], barmode="group")
    comparison_chart.update_traces(hovertemplate="<b>%{fullData.name}</b><br>Klasifikasi: %{x}<br>Nilai: Rp%{y:,.0f}<extra></extra>")
    with st.container(border=True):
        st.subheader("Pagu dan realisasi menurut klasifikasi belanja", icon=":material/account_tree:")
        st.caption("Satuan: rupiah (Rp) · data simulasi")
        st.plotly_chart(
            style_plotly_figure(comparison_chart, title="Perbandingan pagu dan realisasi", x_title="Klasifikasi belanja", y_title="Nilai (Rp)", currency_axis=True),
            width="stretch",
            theme=None,
            config=chart_config(),
            alt="Perbandingan pagu dan realisasi simulasi menurut klasifikasi belanja.",
        )

    monthly = apbn.groupby("period", as_index=False)["realization"].sum().rename(columns={"period": "Periode", "realization": "Realisasi"})
    monthly["Perubahan periode (%)"] = monthly["Realisasi"].pct_change() * 100
    trend_chart = px.line(monthly, x="Periode", y="Realisasi", markers=True)
    trend_chart.update_traces(hovertemplate="Periode: %{x}<br>Realisasi: Rp%{y:,.0f}<extra></extra>")
    with st.container(border=True):
        st.subheader("Tren realisasi bulanan", icon=":material/trending_up:")
        st.caption("Satuan: rupiah (Rp) · perubahan dibanding periode sebelumnya tersedia di tabel")
        st.plotly_chart(
            style_plotly_figure(trend_chart, title="Realisasi per bulan", x_title="Periode", y_title="Realisasi (Rp)", currency_axis=True),
            width="stretch",
            theme=None,
            config=chart_config(),
            alt="Tren realisasi APBN simulasi per bulan.",
        )

    comparison = aggregate_regions(apbn).rename(
        columns={"region": "Wilayah", "allocation": "Pagu", "realization": "Realisasi", "remaining": "Sisa anggaran", "realization_pct": "Realisasi (%)"}
    )
    with st.container(border=True):
        st.subheader("Perbandingan regional", icon=":material/compare:")
        st.dataframe(
            comparison,
            width="stretch",
            hide_index=True,
            column_config={
                "Pagu": currency_column("Pagu"),
                "Realisasi": currency_column("Realisasi"),
                "Sisa anggaran": currency_column("Sisa anggaran"),
                "Realisasi (%)": percentage_column("Realisasi (%)"),
            },
            alt="Perbandingan pagu, realisasi, sisa anggaran, dan persentase realisasi simulasi antarwilayah.",
        )

    with st.container(border=True):
        st.subheader("Analisis perubahan periode", icon=":material/update:")
        st.dataframe(
            monthly[["Periode", "Realisasi", "Perubahan periode (%)"]],
            width="stretch",
            hide_index=True,
            column_config={"Realisasi": currency_column("Realisasi"), "Perubahan periode (%)": percentage_column("Perubahan periode (%)")},
            alt="Perubahan realisasi simulasi dibanding periode sebelumnya.",
        )
else:
    st.warning("Tidak ada data yang cocok dengan filter.", icon=":material/filter_alt_off:")

metadata_expander(data["metadata"], apbn["dataset_id"].unique().tolist() if not apbn.empty else [])
