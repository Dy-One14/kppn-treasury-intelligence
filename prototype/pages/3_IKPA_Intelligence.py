from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from kppn_treasury.storage import load_saved_ikpa_batches
from kppn_treasury.services import validate_dataset
from kppn_treasury.ui import chart_config, classification_badge, configure_page, metadata_expander, render_hero, render_kpi_grid, style_plotly_figure

configure_page("IKPA Intelligence", data_classification="PUBLIC")
ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "data" / "public"
satker_path = PUBLIC / "ikpa_satker_2026.csv"
scores_path = PUBLIC / "ikpa_scores.csv"
archive_path = PUBLIC / "ikpa_archive_register.csv"
metadata_path = PUBLIC / "dataset_metadata.csv"

satker = pd.read_csv(satker_path, dtype={"kode_ba": str, "kode_satker": str})
base_scores = pd.read_csv(scores_path, dtype={"kode_ba": str, "kode_satker": str})
archive = pd.read_csv(archive_path)
metadata = pd.read_csv(metadata_path)
validate_dataset(metadata, base_scores)

# If an administrator has stored a verified batch, it supersedes built-in rows for the same period.
saved = load_saved_ikpa_batches()
if not saved.empty:
    saved_periods = set(saved["period"].astype(str))
    satker = pd.concat([satker[~satker["period"].isin(saved_periods)], saved], ignore_index=True)
    extra_metadata = []
    for period in sorted(saved_periods):
        extra_metadata.append({
            "dataset_id": f"PUB-IKPA-LLG-{period}",
            "dataset_name": f"IKPA KPPN Lubuk Linggau — {period}",
            "data_classification": "PUBLIC",
            "data_source": "Workbook yang diunggah melalui Admin Data dan lolos validasi teknis",
            "reporting_period": period,
            "indicator_definition": "Nilai indikator dan Nilai Akhir disalin dari workbook; tidak dihitung ulang.",
            "data_owner": "KPPN Lubuk Linggau — publikasi dikonfirmasi administrator",
            "validation_status": "Validated",
            "publication_status": "Published",
            "last_updated_at": "Tercatat pada batch database",
        })
    metadata = pd.concat([metadata, pd.DataFrame(extra_metadata)], ignore_index=True).drop_duplicates("dataset_id", keep="last")
    saved_scores = saved.melt(
        id_vars=["dataset_id", "data_classification", "period", "region", "kode_ba", "kode_satker", "satker", "nilai_akhir"],
        value_vars=[column for column in [
            "Revisi DIPA", "Deviasi Halaman III DIPA", "Penyerapan Anggaran",
            "Belanja Kontraktual", "Penyelesaian Tagihan", "Pengelolaan UP dan TUP", "Capaian Output",
        ] if column in saved.columns],
        var_name="indicator",
        value_name="score",
    )
    base_scores = base_scores[~base_scores["period"].isin(saved_periods)]
    base_scores = pd.concat([base_scores, saved_scores], ignore_index=True)

render_hero(
    "IKPA Intelligence",
    "Analisis kinerja pelaksanaan anggaran tingkat satker berdasarkan workbook sumber KPPN Lubuk Linggau.",
    "PUBLIC DATA · SATKER PERFORMANCE",
)
st.caption("Sumber utama: workbook Indikator Pelaksanaan Anggaran Satker, sheet Data. Nilai Akhir disalin dari sumber dan tidak dihitung ulang.")
classification_badge(satker)

periods = sorted(satker["period"].dropna().unique())
month_names = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
def period_label(value: str) -> str:
    year, month = value.split("-")
    return f"{month_names[int(month)-1]} {year}"
selected_period = st.selectbox("Periode laporan", periods, index=len(periods)-1, format_func=period_label)
period_satker = satker[satker["period"] == selected_period].copy()
period_scores = base_scores[base_scores["period"] == selected_period].copy()
if period_scores.empty and selected_period == "2026-08":
    period_scores = base_scores.copy()

render_kpi_grid([
    ("Periode", period_label(selected_period)),
    ("Jumlah satker", f"{period_satker['kode_satker'].nunique():,}"),
    ("Rata-rata Nilai Akhir", f"{period_satker['nilai_akhir'].mean():.2f}".replace(".", ",")),
    ("Rentang Nilai Akhir", f"{period_satker['nilai_akhir'].min():.2f}–{period_satker['nilai_akhir'].max():.2f}".replace(".", ",")),
])

if period_satker.empty:
    st.warning("Belum ada data satker untuk periode yang dipilih.")
else:
    indicator = period_scores.groupby("indicator", as_index=False).agg(
        mean_score=("score", "mean"), min_score=("score", "min"), max_score=("score", "max"), observations=("score", "count")
    ).sort_values("mean_score")
    left, right = st.columns([1.2, 1])
    with left.container(border=True):
        st.subheader("Rata-rata nilai indikator")
        st.caption("Rata-rata deskriptif antar-satker; bukan bobot atau kontribusi resmi terhadap Nilai Akhir.")
        fig = px.bar(indicator, x="mean_score", y="indicator", orientation="h", text_auto=".2f", range_x=[0, 100])
        st.plotly_chart(style_plotly_figure(fig, title="Rata-rata tujuh indikator", x_title="Nilai rata-rata", y_title=""), width="stretch", theme=None, config=chart_config())
    with right.container(border=True):
        st.subheader("Distribusi Nilai Akhir")
        dist = px.histogram(period_satker, x="nilai_akhir", nbins=10, color_discrete_sequence=["#00B5E2"])
        st.plotly_chart(style_plotly_figure(dist, title="Sebaran nilai antar-satker", x_title="Nilai Akhir", y_title="Jumlah satker"), width="stretch", theme=None, config=chart_config())

    top, bottom = st.columns(2)
    with top.container(border=True):
        st.subheader("Top 5 satker")
        st.dataframe(period_satker.nlargest(5, "nilai_akhir")[["kode_satker", "satker", "nilai_akhir"]].rename(columns={"kode_satker":"Kode Satker", "satker":"Nama Satker", "nilai_akhir":"Nilai Akhir"}), width="stretch", hide_index=True)
    with bottom.container(border=True):
        st.subheader("Bottom 5 satker")
        st.dataframe(period_satker.nsmallest(5, "nilai_akhir")[["kode_satker", "satker", "nilai_akhir"]].rename(columns={"kode_satker":"Kode Satker", "satker":"Nama Satker", "nilai_akhir":"Nilai Akhir"}), width="stretch", hide_index=True)

    with st.container(border=True):
        st.subheader("Pencarian dan pemeringkatan satker")
        query = st.text_input("Cari kode atau nama satker", placeholder="Masukkan kode atau nama satker")
        filtered = period_satker.copy()
        if query.strip():
            mask = filtered["kode_satker"].astype(str).str.contains(query.strip(), case=False, na=False) | filtered["satker"].str.contains(query.strip(), case=False, na=False)
            filtered = filtered[mask]
        filtered = filtered.sort_values(["nilai_akhir", "satker"], ascending=[False, True]).reset_index(drop=True)
        filtered.insert(0, "Peringkat", range(1, len(filtered)+1))
        st.dataframe(
            filtered[["Peringkat", "kode_ba", "kode_satker", "satker", "nilai_akhir", "dispensasi_spm_pengurangan"]].rename(
                columns={"kode_ba":"Kode BA", "kode_satker":"Kode Satker", "satker":"Nama Satker", "nilai_akhir":"Nilai Akhir", "dispensasi_spm_pengurangan":"Pengurangan Dispensasi SPM"}
            ),
            width="stretch", hide_index=True,
            column_config={"Nilai Akhir": st.column_config.NumberColumn(format="%.2f"), "Pengurangan Dispensasi SPM": st.column_config.NumberColumn(format="%.2f")},
        )
        st.download_button(
            "Unduh peringkat satker (CSV)",
            filtered.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"peringkat_ikpa_{selected_period}.csv",
            mime="text/csv",
        )

    with st.container(border=True):
        st.subheader("Indikator untuk ditinjau")
        if indicator.empty:
            st.info("Data indikator tidak tersedia untuk periode ini.")
        else:
            low = indicator[indicator["mean_score"] < 80]
            st.caption("Ambang 80 merupakan penanda analitis internal untuk membantu peninjauan, bukan ambang resmi penilaian IKPA.")
            if low.empty:
                st.success("Tidak ada rata-rata indikator di bawah ambang analitis 80.")
            else:
                st.dataframe(low.rename(columns={"indicator":"Indikator", "mean_score":"Rata-rata", "min_score":"Minimum", "max_score":"Maksimum", "observations":"Jumlah satker"}), width="stretch", hide_index=True)

    st.caption("Catatan: nilai akhir dan indikator berasal dari kolom workbook. Statistik rata-rata dihitung secara deskriptif. Tidak ada pembobotan atau rekonstruksi formula resmi.")

with st.container(border=True):
    st.subheader("Arsip historis 2022–2025")
    st.warning("Workbook historis yang diterima hanya memuat identitas laporan dan kode KPPN, tanpa tabel nilai numerik. Arsip ditampilkan sebagai register sumber; grafik tren tahunan belum dapat dihitung.", icon=":material/info:")
    st.dataframe(archive[archive["year"].between(2022, 2025)], width="stretch", hide_index=True)

metadata_expander(metadata, ["PUB-IKPA-LLG-2026-08"])
