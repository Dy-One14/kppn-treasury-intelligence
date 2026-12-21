from pathlib import Path

import streamlit as st

from kppn_treasury.services import load_prototype_data
from kppn_treasury.ui import configure_page, render_hero

ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "prototype" / "assets"
PHOTO = ASSET_DIR / "kppn-lubuk-linggau-building-banner.webp"

configure_page("Beranda")
data = load_prototype_data(include_classifications=["PUBLIC", "SIMULATED"])

# --- Institutional landing hero ------------------------------------------------
hero_left, hero_right = st.columns([1.35, 0.9], gap="large", vertical_alignment="center")
with hero_left:
    render_hero(
        "KPPN Treasury Intelligence",
        "Integrated Treasury Monitoring & Intelligence untuk mendukung pemantauan "
        "pelaksanaan APBN, evaluasi kinerja satker, dan analisis fiskal regional.",
        "KPPN LUBUK LINGGAU · TREASURY INTELLIGENCE",
    )
    st.markdown(
        '<div class="kti-note"><b>Ruang kerja analisis perbendaharaan.</b> '
        'Gunakan modul di bawah untuk menelusuri indikator, tren, dan informasi '
        'sesuai sumber serta klasifikasi datanya.</div>',
        unsafe_allow_html=True,
    )
with hero_right:
    if PHOTO.exists():
        st.image(str(PHOTO), use_container_width=True, caption="KPPN Lubuk Linggau")

# --- At-a-glance ---------------------------------------------------------------
st.markdown('<div class="kti-overline">AT A GLANCE · PLATFORM OVERVIEW</div>', unsafe_allow_html=True)
st.subheader("Satu ruang kerja untuk insight perbendaharaan", divider="gray")
public_ikpa = data["ikpa"]
satker_count = (
    public_ikpa["kode_satker"].nunique()
    if not public_ikpa.empty and "kode_satker" in public_ikpa.columns
    else 0
)
simulated_count = sum(len(data[key]) for key in ("apbn", "fiscal"))

k1, k2, k3 = st.columns(3)
with k1:
    st.metric("Observasi IKPA publik", f"{len(public_ikpa):,}", border=True)
with k2:
    st.metric("Satker dalam dataset IKPA", f"{satker_count:,}", border=True)
with k3:
    st.metric("Observasi APBN & fiskal simulasi", f"{simulated_count:,}", border=True)

st.caption(
    "IKPA menggunakan dataset publik yang tersedia pada repository. "
    "Dataset APBN dan fiskal regional pada prototype tetap berstatus SIMULATED."
)

# --- Module launcher ------------------------------------------------------------
st.markdown('<div class="kti-overline">WORKSPACE</div>', unsafe_allow_html=True)
st.subheader("Jelajahi modul", divider="gray")
modules = [
    (
        "Executive Dashboard",
        "Ringkasan indikator utama, kinerja IKPA, realisasi anggaran, dan highlight eksekutif.",
        "pages/1_Executive_Dashboard.py",
        ":material/space_dashboard:",
    ),
    (
        "Monitoring APBN",
        "Pemantauan pagu, realisasi, klasifikasi belanja, dan tren anggaran.",
        "pages/2_Monitoring_APBN.py",
        ":material/account_balance_wallet:",
    ),
    (
        "IKPA Intelligence",
        "Analisis nilai akhir, indikator, distribusi, dan peringkat satuan kerja.",
        "pages/3_IKPA_Intelligence.py",
        ":material/monitoring:",
    ),
    (
        "Pemantauan Fiskal Regional",
        "Eksplorasi komponen fiskal dan perbandingan wilayah kerja.",
        "pages/4_Pemantauan_Fiskal_Regional.py",
        ":material/map:",
    ),
    (
        "Reporting Center",
        "Pratinjau dan ekspor laporan dengan kontrol klasifikasi data.",
        "pages/5_Reporting_Center.py",
        ":material/description:",
    ),
    (
        "Admin Data",
        "Validasi unggahan, pengelolaan batch, dan pemeriksaan data.",
        "pages/6_Admin_Data.py",
        ":material/database:",
    ),
]

for start in range(0, len(modules), 3):
    columns = st.columns(3, gap="medium")
    for column, (name, description, page_path, icon) in zip(columns, modules[start : start + 3]):
        with column:
            with st.container(border=True):
                st.markdown(f'<div class="kti-module-title">{name}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="kti-module-desc">{description}</div>', unsafe_allow_html=True)
                st.page_link(page_path, label="Buka workspace", icon=icon, use_container_width=True)

# --- Data transparency ----------------------------------------------------------
st.markdown('<div class="kti-overline">DATA GOVERNANCE</div>', unsafe_allow_html=True)
st.subheader("Transparansi dan batas penggunaan data", divider="gray")
with st.container(border=True):
    st.markdown("**Klasifikasi sumber data**")
    public_col, simulated_col = st.columns(2)
    with public_col:
        st.badge("PUBLIC", color="blue")
        st.caption(
            "Dataset IKPA publik ditampilkan sesuai workbook sumber dan periode "
            "yang tercatat pada metadata."
        )
    with simulated_col:
        st.badge("SIMULATED", color="orange")
        st.caption(
            "Dataset APBN dan fiskal regional merupakan data simulasi untuk "
            "demonstrasi fungsi aplikasi, bukan angka realisasi resmi."
        )

st.divider()
st.markdown('<div class="kti-footnote">KPPN Treasury Intelligence · KPPN Lubuk Linggau · Prototype analitik untuk mendukung pemantauan dan pengambilan keputusan.</div>', unsafe_allow_html=True)
