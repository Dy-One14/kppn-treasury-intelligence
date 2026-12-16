import streamlit as st

from kppn_treasury.governance import most_restrictive_classification
from kppn_treasury.services import dataframe_to_excel, dataframe_to_pdf, filter_frame, load_prototype_data, report_allowed, summarize_apbn
from kppn_treasury.ui import classification_badge, common_filters, configure_page, currency_column, format_percentage, format_rupiah, metadata_expander, render_kpi_grid

configure_page("Reporting Center")
data = load_prototype_data()
periods, regions, classifications = common_filters(data, "report")

with st.container(border=True):
    st.subheader("Ruang lingkup laporan", icon=":material/description:")
    control_left, control_right = st.columns([2, 1], vertical_alignment="bottom")
    with control_left:
        module = st.selectbox("Modul laporan", ["Monitoring APBN", "IKPA Intelligence", "Pemantauan Fiskal Regional"])
    with control_right:
        public_report = st.toggle("Mode laporan publik", value=True, help="Hanya PUBLIC + Validated + Published yang diizinkan. Mode ini menolak SIMULATED dan INTERNAL.")

frame_key = {"Monitoring APBN": "apbn", "IKPA Intelligence": "ikpa", "Pemantauan Fiskal Regional": "fiscal"}[module]
report_data = filter_frame(data[frame_key], periods, regions, classifications)
st.subheader("Pratinjau laporan", icon=":material/preview:")

if report_data.empty:
    st.warning("Tidak ada data untuk pratinjau.", icon=":material/filter_alt_off:")
elif public_report and not report_allowed(report_data, data["metadata"], public_only=True):
    st.error("Ekspor publik ditolak: hasil memuat data SIMULATED atau INTERNAL, atau metadata belum publikasi resmi.", icon=":material/block:")
else:
    classification = most_restrictive_classification(report_data["data_classification"])
    classification_badge(report_data)
    st.caption(f"Modul: {module} · Observasi: {len(report_data)} · Periode/wilayah mengikuti filter aktif di sidebar.")
    if frame_key == "apbn":
        summary = summarize_apbn(report_data)
        render_kpi_grid([("Pagu", format_rupiah(summary["allocation"])), ("Realisasi", format_rupiah(summary["realization"])), ("Realisasi (%)", format_percentage(summary["realization_pct"]))])
        preview_config = {"allocation": currency_column("Pagu"), "realization": currency_column("Realisasi")}
    else:
        render_kpi_grid([("Observasi dalam ruang lingkup", str(len(report_data))), ("Klasifikasi", classification)])
        preview_config = {}
        if "score" in report_data:
            preview_config["score"] = st.column_config.NumberColumn("Skor ilustratif", format="%.1f")
        if "amount" in report_data:
            preview_config["amount"] = currency_column("Nilai")

    with st.container(border=True):
        st.subheader("Data laporan", icon=":material/table_chart:")
        st.dataframe(report_data, width="stretch", hide_index=True, column_config=preview_config, alt="Pratinjau data untuk laporan prototype sesuai ruang lingkup yang dipilih.")
    download_left, download_right = st.columns(2)
    download_left.download_button("Unduh Excel", dataframe_to_excel(report_data, module, classification), file_name="kppn_treasury_prototype.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", icon=":material/table_view:", width="stretch")
    download_right.download_button("Unduh PDF", dataframe_to_pdf(report_data, module, classification), file_name="kppn_treasury_prototype.pdf", mime="application/pdf", icon=":material/picture_as_pdf:", width="stretch")

metadata_expander(data["metadata"], report_data["dataset_id"].unique().tolist() if not report_data.empty else [])
