from kppn_treasury.services import load_prototype_data
from kppn_treasury.ui import configure_page, metadata_expander
import streamlit as st

configure_page("Beranda")
data = load_prototype_data()
st.header("Pusat demonstrasi intelijen perbendaharaan")
st.write("Gunakan navigasi halaman untuk Executive Dashboard, Monitoring APBN, IKPA Intelligence, Pemantauan Fiskal Regional, dan Reporting Center.")
st.info("Tidak ada koneksi ke SAKTI, SPAN, basis data produksi, atau layanan eksternal. Otorisasi produksi tidak diimplementasikan.")
metadata_expander(data["metadata"], data["metadata"]["dataset_id"].tolist())
