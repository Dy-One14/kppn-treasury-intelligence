import plotly.express as px
import streamlit as st

from kppn_treasury.services import filter_frame, load_prototype_data
from kppn_treasury.ui import (
    chart_config,
    classification_badge,
    common_filters,
    configure_page,
    currency_column,
    format_rupiah,
    metadata_expander,
    render_kpi_grid,
    render_page_intro,
    style_plotly_figure,
)

configure_page("Pemantauan Fiskal Regional")
render_page_intro("REGIONAL FISCAL INTELLIGENCE", "Bandingkan komponen fiskal antarwilayah kerja dan telusuri perubahannya dari waktu ke waktu.", source="Dataset fiskal simulasi · tiga wilayah kerja.")
data = load_prototype_data()
periods, regions, classifications = common_filters(data, "fiscal")
fiscal = filter_frame(data["fiscal"], periods, regions, classifications)
classification_badge(fiscal)
st.caption("Cakupan: Kota Lubuk Linggau, Kabupaten Musi Rawas, dan Kabupaten Musi Rawas Utara. Nilai hanya berasal dari dataset fiskal simulasi ini; tidak ada inferensi alokasi geografis.")

if not fiscal.empty:
    totals = fiscal.groupby("component", as_index=False)["amount"].sum()
    render_kpi_grid([(f"{row.component} (ilustratif)", format_rupiah(float(row.amount))) for row in totals.itertuples(index=False)])
    region_component = fiscal.groupby(["region", "component"], as_index=False)["amount"].sum().rename(columns={"region": "Wilayah", "component": "Komponen", "amount": "Nilai"})
    comparison_chart = px.bar(region_component, x="Wilayah", y="Nilai", color="Komponen", barmode="group")
    comparison_chart.update_traces(hovertemplate="<b>%{fullData.name}</b><br>Wilayah: %{x}<br>Nilai: Rp%{y:,.0f}<extra></extra>")
    with st.container(border=True):
        st.subheader("Perbandingan APBN dan TKD regional", icon=":material/compare_arrows:")
        st.caption("Satuan: rupiah (Rp) · data simulasi")
        st.plotly_chart(style_plotly_figure(comparison_chart, title="Komponen fiskal menurut wilayah", x_title="Wilayah", y_title="Nilai (Rp)", currency_axis=True), width="stretch", theme=None, config=chart_config(), alt="Perbandingan nilai APBN belanja dan TKD simulasi pada tiga wilayah kerja.")

    trend = fiscal.groupby(["period", "component"], as_index=False)["amount"].sum().rename(columns={"period": "Periode", "component": "Komponen", "amount": "Nilai"})
    trend_chart = px.line(trend, x="Periode", y="Nilai", color="Komponen", markers=True)
    trend_chart.update_traces(hovertemplate="<b>%{fullData.name}</b><br>Periode: %{x}<br>Nilai: Rp%{y:,.0f}<extra></extra>")
    with st.container(border=True):
        st.subheader("Tren fiskal bulanan", icon=":material/show_chart:")
        st.plotly_chart(style_plotly_figure(trend_chart, title="Perkembangan komponen fiskal", x_title="Periode", y_title="Nilai (Rp)", currency_axis=True), width="stretch", theme=None, config=chart_config(), alt="Tren nilai APBN belanja dan TKD simulasi per bulan.")

    composition_chart = px.pie(totals.rename(columns={"component": "Komponen", "amount": "Nilai"}), names="Komponen", values="Nilai", color_discrete_sequence=["#1769AA", "#D5A52B"])
    composition_chart.update_traces(hovertemplate="%{label}<br>Nilai: Rp%{value:,.0f}<br>Porsi: %{percent}<extra></extra>")
    with st.container(border=True):
        st.subheader("Komposisi fiskal", icon=":material/pie_chart:")
        st.plotly_chart(style_plotly_figure(composition_chart, title="Komposisi agregat (ilustratif)"), width="stretch", theme=None, config=chart_config(), alt="Komposisi agregat nilai APBN belanja dan TKD dalam data simulasi.")

    with st.container(border=True):
        st.subheader("Ringkasan regional", icon=":material/table_chart:")
        st.dataframe(region_component, width="stretch", hide_index=True, column_config={"Nilai": currency_column("Nilai")}, alt="Ringkasan nilai komponen fiskal simulasi menurut wilayah.")
else:
    st.warning("Tidak ada data yang cocok dengan filter.", icon=":material/filter_alt_off:")

metadata_expander(data["metadata"], fiscal["dataset_id"].unique().tolist() if not fiscal.empty else [])
