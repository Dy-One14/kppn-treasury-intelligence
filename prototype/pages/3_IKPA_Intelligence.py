import plotly.express as px
import streamlit as st

from kppn_treasury.analytics import early_warning_declines, indicator_distribution, rank_satker_by_period
from kppn_treasury.excel_intake import validate_ikpa_excel
from kppn_treasury.services import filter_frame, ikpa_summary, load_prototype_data
from kppn_treasury.ui import (
    chart_config,
    classification_badge,
    common_filters,
    configure_page,
    metadata_expander,
    render_kpi_grid,
    style_plotly_figure,
)

configure_page("IKPA Intelligence")
data = load_prototype_data()
periods, regions, classifications = common_filters(data, "ikpa")
ikpa = filter_frame(data["ikpa"], periods, regions, classifications)
st.warning(
    "Metodologi IKPA resmi tidak disertakan dalam sumber prototype. Semua skor adalah rerata ilustratif tanpa bobot dan tidak boleh dipakai sebagai penilaian IKPA resmi.",
    icon=":material/info:",
)
classification_badge(ikpa)

if not ikpa.empty:
    render_kpi_grid([("Rerata skor ilustratif", f"{ikpa['score'].mean():.1f} / 100")])
    indicator = indicator_distribution(ikpa).rename(columns={"indicator": "Indikator", "mean_score": "Rerata skor", "min_score": "Skor minimum", "max_score": "Skor maksimum", "observations": "Observasi"})
    indicator_chart = px.bar(indicator, x="Indikator", y="Rerata skor", text_auto=".1f", range_y=[0, 100], color="Indikator")
    indicator_chart.update_traces(hovertemplate="Indikator: %{x}<br>Rerata skor: %{y:.1f}<extra></extra>")
    with st.container(border=True):
        st.subheader("Performa indikator", icon=":material/bar_chart:")
        st.caption("Skor ilustratif pada skala 0–100")
        st.plotly_chart(
            style_plotly_figure(indicator_chart, title="Rerata skor menurut indikator", x_title="Indikator", y_title="Skor ilustratif"),
            width="stretch", theme=None, config=chart_config(),
            alt="Rerata skor ilustratif untuk setiap indikator IKPA dalam data simulasi.",
        )
    attention = indicator[indicator["Rerata skor"] < 80]
    with st.container(border=True):
        st.subheader("Indikator membutuhkan perhatian", icon=":material/priority_high:")
        if attention.empty:
            st.success("Tidak ada indikator di bawah ambang ilustratif 80.", icon=":material/check_circle:")
        else:
            st.dataframe(attention, width="stretch", hide_index=True, alt="Indikator ilustratif dengan rerata skor di bawah 80.")

    ranking = ikpa_summary(ikpa).rename(columns={"satker": "Satker", "region": "Wilayah", "illustrative_ikpa_score": "Skor ilustratif", "data_classification": "Klasifikasi"})
    with st.container(border=True):
        st.subheader("Peringkat satker", icon=":material/leaderboard:")
        st.caption("Peringkat berdasarkan rerata skor ilustratif, bukan hasil IKPA resmi.")
        st.dataframe(ranking, width="stretch", hide_index=True, column_config={"Skor ilustratif": st.column_config.NumberColumn("Skor ilustratif", format="%.1f")}, alt="Peringkat satker berdasarkan rerata skor ilustratif.")

    distribution_chart = px.histogram(ranking, x="Skor ilustratif", nbins=5, color_discrete_sequence=["#1769AA"])
    distribution_chart.update_traces(hovertemplate="Rentang skor: %{x}<br>Jumlah satker: %{y}<extra></extra>")
    with st.container(border=True):
        st.subheader("Distribusi performa satker", icon=":material/insights:")
        st.plotly_chart(style_plotly_figure(distribution_chart, title="Distribusi skor satker", x_title="Skor ilustratif", y_title="Jumlah satker"), width="stretch", theme=None, config=chart_config(), alt="Distribusi jumlah satker menurut rentang skor ilustratif.")

    ranking_by_period = rank_satker_by_period(ikpa)
    latest_period = sorted(ranking_by_period["period"].unique())[-1]
    latest_ranking = ranking_by_period[ranking_by_period["period"] == latest_period].rename(columns={"rank": "Peringkat", "satker": "Satker", "illustrative_score": "Skor ilustratif"})
    top, bottom = st.columns(2)
    with top.container(border=True):
        st.subheader("Top 5 satker", icon=":material/arrow_upward:")
        st.caption(f"Periode {latest_period}")
        st.dataframe(latest_ranking.nsmallest(5, "Peringkat")[["Peringkat", "Satker", "Skor ilustratif"]], width="stretch", hide_index=True, alt="Lima satker dengan skor ilustratif tertinggi pada periode terakhir.")
    with bottom.container(border=True):
        st.subheader("Bottom 5 satker", icon=":material/arrow_downward:")
        st.caption(f"Periode {latest_period}")
        st.dataframe(latest_ranking.nlargest(5, "Peringkat")[["Peringkat", "Satker", "Skor ilustratif"]], width="stretch", hide_index=True, alt="Lima satker dengan skor ilustratif terendah pada periode terakhir.")

    warnings = early_warning_declines(ikpa)
    with st.container(border=True):
        st.subheader("Peringatan dini perubahan skor", icon=":material/notification_important:")
        st.caption("Aturan demonstrasi: penurunan pada dua periode tersedia terakhir untuk satker dan indikator yang sama.")
        if warnings.empty:
            st.success("Tidak ada penurunan yang dapat dievaluasi dari periode yang dipilih.", icon=":material/check_circle:")
        else:
            st.warning(f"Terdapat {len(warnings)} penurunan skor ilustratif yang perlu ditinjau.", icon=":material/warning:")
            st.dataframe(warnings, width="stretch", hide_index=True, column_config={"previous_score": st.column_config.NumberColumn("Skor sebelumnya", format="%.1f"), "current_score": st.column_config.NumberColumn("Skor terkini", format="%.1f"), "change": st.column_config.NumberColumn("Perubahan", format="%.1f")}, alt="Daftar perubahan turun pada skor ilustratif antara dua periode terakhir.")
else:
    st.warning("Tidak ada data yang cocok dengan filter.", icon=":material/filter_alt_off:")

metadata_expander(data["metadata"], ikpa["dataset_id"].unique().tolist() if not ikpa.empty else [])
with st.expander("Validasi template Excel IKPA (lokal, tanpa penyimpanan)", icon=":material/upload_file:"):
    st.caption("Berkas tidak disimpan atau dieksekusi. Hanya XLSX tanpa macro, maksimum 10 MB, dengan struktur template yang diizinkan.")
    uploaded = st.file_uploader("Pilih template IKPA", type=["xlsx"], key="ikpa-template-check")
    if uploaded is not None:
        result = validate_ikpa_excel(uploaded.getvalue(), uploaded.name)
        (st.success if result.valid else st.error)(" ".join(result.messages))
