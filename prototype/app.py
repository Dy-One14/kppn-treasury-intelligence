from pathlib import Path

import streamlit as st

from kppn_treasury.services import load_prototype_data
from kppn_treasury.ui import configure_page, render_hero

ROOT = Path(__file__).resolve().parents[1]
PHOTO = ROOT / "prototype" / "assets" / "kppn-lubuk-linggau-building.webp"

configure_page("Beranda")
data = load_prototype_data(include_classifications=["PUBLIC", "SIMULATED"])
render_hero(
    "KPPN Treasury Intelligence",
    "Pusat pemantauan APBN, kinerja pelaksanaan anggaran, dan informasi fiskal regional untuk mendukung analisis perbendaharaan.",
    "KPPN LUBUK LINGGAU · TREASURY INTELLIGENCE",
)
left, right = st.columns([1.2, 1], vertical_alignment="center")
with left:
    st.subheader("Satu ruang kerja untuk insight perbendaharaan")
    st.write(
        "Platform ini mengintegrasikan ringkasan eksekutif, monitoring APBN, "
        "analisis IKPA, pemantauan fiskal regional, dan pelaporan dalam satu antarmuka."
    )
    st.markdown(
        '<div class="kti-note"><b>Transparansi data.</b> Data IKPA publik ditampilkan terpisah '
        'dari dataset APBN dan fiskal simulasi. Setiap halaman menyertakan sumber dan periode data.</div>',
        unsafe_allow_html=True,
    )
with right:
    if PHOTO.exists():
        st.image(str(PHOTO), use_container_width=True, caption="KPPN Lubuk Linggau")

st.subheader("Modul aplikasi", divider="gray")
modules = [
    ("Executive Dashboard", "Ringkasan indikator utama dan status sumber data.", "1_Executive_Dashboard"),
    ("Monitoring APBN", "Pemantauan pagu, realisasi, dan tren anggaran.", "2_Monitoring_APBN"),
    ("IKPA Intelligence", "Analisis nilai akhir, indikator, dan peringkat satker.", "3_IKPA_Intelligence"),
    ("Pemantauan Fiskal Regional", "Perbandingan komponen fiskal wilayah kerja.", "4_Pemantauan_Fiskal_Regional"),
    ("Reporting Center", "Pratinjau dan ekspor laporan berdasarkan klasifikasi.", "5_Reporting_Center"),
    ("Admin Data", "Validasi unggahan Excel dan pengelolaan batch IKPA.", "6_Admin_Data"),
]
cols = st.columns(3)
for i, (name, description, _) in enumerate(modules):
    with cols[i % 3]:
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.caption(description)

public_ikpa = data["ikpa"]
simulated_count = sum(len(data[key]) for key in ("apbn", "fiscal"))
st.divider()
a, b, c = st.columns(3)
a.metric("Observasi IKPA publik", f"{len(public_ikpa):,}")
b.metric("Satker pada periode aktif", f"{public_ikpa['kode_satker'].nunique():,}" if not public_ikpa.empty and "kode_satker" in public_ikpa else "0")
c.metric("Observasi APBN & fiskal simulasi", f"{simulated_count:,}")
st.caption("Sumber IKPA: workbook Indikator Pelaksanaan Anggaran Satker KPPN Lubuk Linggau, periode Agustus 2026. APBN dan fiskal pada modul terkait tetap berlabel SIMULATED.")
