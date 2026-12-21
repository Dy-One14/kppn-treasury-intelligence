from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd
import streamlit as st

from kppn_treasury.governance import most_restrictive_classification
from kppn_treasury.reporting import build_report_pdf, build_report_workbook
from kppn_treasury.services import filter_frame, load_prototype_data, summarize_apbn
from kppn_treasury.storage import database_status, load_report_history, save_report_history
from kppn_treasury.ui import (
    classification_badge, common_filters, configure_page, format_percentage,
    format_rupiah, metadata_expander, render_hero, render_kpi_grid, render_page_intro,
)

configure_page("Reporting Center")
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
render_page_intro("REPORTING & PUBLICATION", "Susun laporan eksekutif dan laporan per modul dengan jejak sumber, klasifikasi, serta kontrol kelayakan publikasi.", source="Ekspor publik hanya untuk seluruh sumber PUBLIC, tervalidasi, dan berstatus Published.")

data = load_prototype_data(include_classifications=["PUBLIC", "SIMULATED"])
periods, regions, classifications = common_filters(data, "report")

render_hero(
    "Treasury Reporting & Publication Center",
    "Pusat penyusunan laporan APBN, IKPA, fiskal regional, dan ringkasan eksekutif berbasis sumber data terpilih.",
    "REPORT GENERATOR · DOCUMENT CONTROL",
)

with st.container(border=True):
    st.subheader("Konfigurasi laporan", icon=":material/tune:")
    col1, col2 = st.columns([1.3, 1], vertical_alignment="bottom")
    with col1:
        report_type = st.selectbox(
            "Jenis laporan",
            ["Laporan Eksekutif (Gabungan)", "Monitoring APBN", "IKPA Intelligence", "Fiskal Regional"],
            help="Laporan gabungan merangkum seluruh modul dan menyertakan tabel rinci pada setiap sheet Excel.",
        )
    with col2:
        report_mode = st.radio(
            "Penggunaan dokumen", ["Analisis internal", "Publikasi publik"], horizontal=True,
            help="Publikasi publik hanya diizinkan jika seluruh sumber berstatus PUBLIC, Validated, dan Published.",
        )
    st.caption("Periode dan wilayah mengikuti filter pada sidebar. Klasifikasi paling ketat akan diterapkan ke seluruh dokumen.")

# Build the public IKPA satker table from the exact source workbook transcription.
ikpa_satker_path = DATA / "public" / "ikpa_satker_2026.csv"
ikpa_satker = pd.read_csv(ikpa_satker_path, dtype={"kode_ba": str, "kode_satker": str}) if ikpa_satker_path.exists() else pd.DataFrame()
if not ikpa_satker.empty:
    ikpa_satker = ikpa_satker.rename(columns={"period": "period", "region": "region"})
    ikpa_satker = filter_frame(ikpa_satker, periods, regions, classifications)

apbn = filter_frame(data["apbn"], periods, regions, classifications)
ikpa_long = filter_frame(data["ikpa"], periods, regions, classifications)
fiscal = filter_frame(data["fiscal"], periods, regions, classifications)

# A report package is assembled from the selected module(s), preserving provenance columns.
frames: dict[str, pd.DataFrame] = {}
summary_rows: list[dict[str, object]] = []
if report_type in ("Laporan Eksekutif (Gabungan)", "Monitoring APBN"):
    frames["Monitoring APBN"] = apbn
    if not apbn.empty:
        s = summarize_apbn(apbn)
        summary_rows.extend([
            {"Indikator": "Total pagu", "Nilai": s["allocation"], "Satuan": "Rupiah"},
            {"Indikator": "Total realisasi", "Nilai": s["realization"], "Satuan": "Rupiah"},
            {"Indikator": "Sisa anggaran", "Nilai": s["remaining"], "Satuan": "Rupiah"},
            {"Indikator": "Realisasi", "Nilai": s["realization_pct"], "Satuan": "%"},
        ])
if report_type in ("Laporan Eksekutif (Gabungan)", "IKPA Intelligence"):
    frames["IKPA Satker"] = ikpa_satker
    frames["IKPA Indikator"] = ikpa_long
    if not ikpa_satker.empty:
        summary_rows.extend([
            {"Indikator": "Jumlah satker IKPA", "Nilai": int(ikpa_satker["kode_satker"].nunique()), "Satuan": "Satker"},
            {"Indikator": "Rata-rata Nilai Akhir", "Nilai": float(ikpa_satker["nilai_akhir"].mean()), "Satuan": "Skor"},
            {"Indikator": "Nilai Akhir tertinggi", "Nilai": float(ikpa_satker["nilai_akhir"].max()), "Satuan": "Skor"},
            {"Indikator": "Nilai Akhir terendah", "Nilai": float(ikpa_satker["nilai_akhir"].min()), "Satuan": "Skor"},
        ])
if report_type in ("Laporan Eksekutif (Gabungan)", "Fiskal Regional"):
    frames["Fiskal Regional"] = fiscal
    if not fiscal.empty:
        by_component = fiscal.groupby("component", as_index=False)["amount"].sum()
        for row in by_component.itertuples(index=False):
            summary_rows.append({"Indikator": f"Total {row.component}", "Nilai": float(row.amount), "Satuan": "Rupiah"})

# Remove empty sheets from the package, but retain explicit empty-state feedback.
frames = {name: frame for name, frame in frames.items() if frame is not None and not frame.empty}
used_ids: set[str] = set()
for frame in frames.values():
    if "dataset_id" in frame.columns:
        used_ids.update(frame["dataset_id"].dropna().astype(str).unique())
metadata = data["metadata"]
if used_ids:
    metadata = metadata[metadata["dataset_id"].isin(used_ids)].copy()
else:
    metadata = pd.DataFrame()

all_rows = [frame for frame in frames.values() if "data_classification" in frame.columns]
if all_rows:
    classification = most_restrictive_classification(pd.concat(all_rows, ignore_index=True)["data_classification"].dropna())
else:
    classification = "UNAVAILABLE"

summary_frame = pd.DataFrame(summary_rows, columns=["Indikator", "Nilai", "Satuan"])
if not summary_frame.empty:
    frames = {"Ringkasan Indikator": summary_frame, **frames}

st.subheader("Pratinjau dan validasi", icon=":material/preview:")
if not frames or all(frame.empty for frame in frames.values()):
    st.warning("Belum ada data untuk kombinasi modul, periode, wilayah, dan klasifikasi yang dipilih.")
else:
    merged_for_badge = pd.concat([f[["data_classification"]] for f in all_rows if "data_classification" in f], ignore_index=True)
    classification_badge(merged_for_badge)
    render_kpi_grid([
        ("Jenis laporan", report_type.replace(" (Gabungan)", "")),
        ("Klasifikasi hasil", classification),
        ("Total baris", f"{sum(len(f) for f in frames.values()):,}"),
        ("Sumber dataset", str(len(used_ids))),
    ])
    if classification != "PUBLIC":
        st.warning("Dokumen mengandung data SIMULATED. Dokumen dapat dibuat untuk analisis, tetapi tidak boleh diperlakukan sebagai laporan resmi atau dipublikasikan.", icon=":material/verified:")
    elif metadata.empty or not all(
        (metadata["validation_status"] == "Validated") & (metadata["publication_status"] == "Published")
    ):
        st.error("Metadata belum memenuhi syarat publikasi. Ekspor publik dinonaktifkan.")
    elif report_mode == "Publikasi publik":
        st.success("Seluruh sumber yang dipilih berstatus PUBLIC, tervalidasi, dan dipublikasikan.")

    tabs = st.tabs(list(frames.keys()))
    for tab, (name, frame) in zip(tabs, frames.items()):
        with tab:
            st.caption(f"{len(frame):,} baris · {len(frame.columns)} kolom")
            st.dataframe(frame, width="stretch", hide_index=True)

    public_allowed = (
        classification == "PUBLIC" and not metadata.empty
        and (metadata["validation_status"] == "Validated").all()
        and (metadata["publication_status"] == "Published").all()
    )
    export_allowed = report_mode == "Analisis internal" or public_allowed
    if report_mode == "Publikasi publik" and not public_allowed:
        st.error("Ekspor publik ditolak: minimal satu sumber bukan PUBLIC atau metadata belum berstatus Validated + Published.", icon=":material/block:")

    if export_allowed:
        period_text = ", ".join(periods) if periods else "Semua periode"
        region_text = ", ".join(regions) if regions else "Semua wilayah"
        title = report_type
        excel_bytes = build_report_workbook(title, classification, periods, regions, frames, metadata, {})
        pdf_bytes = build_report_pdf(title, classification, periods, regions, frames, metadata, {})
        safe_type = {"Laporan Eksekutif (Gabungan)": "eksekutif", "Monitoring APBN": "apbn", "IKPA Intelligence": "ikpa", "Fiskal Regional": "fiskal"}[report_type]
        stamp = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S")
        xlsx_name = f"KTI_{safe_type}_{stamp}.xlsx"
        pdf_name = f"KTI_{safe_type}_{stamp}.pdf"
        with st.container(border=True):
            st.subheader("Pembuatan dokumen", icon=":material/file_download:")
            st.caption("Excel memuat seluruh baris pada setiap sheet. PDF menampilkan tabel ringkas; jika data panjang, gunakan Excel untuk detail lengkap.")
            if st.button("Buat dan catat laporan", type="primary", width="stretch", icon=":material/description:"):
                now = datetime.now().astimezone().isoformat(timespec="seconds")
                generated = []
                for fmt, fname, payload in (("XLSX", xlsx_name, excel_bytes), ("PDF", pdf_name, pdf_bytes)):
                    record = {
                        "report_id": str(uuid4()), "created_at": now, "report_title": title,
                        "report_format": fmt, "data_classification": classification,
                        "period_scope": period_text, "region_scope": region_text,
                        "row_count": int(sum(len(f) for f in frames.values())), "file_name": fname,
                    }
                    persisted = save_report_history(record, payload)
                    generated.append({**record, "file_bytes": payload, "persisted": persisted})
                st.session_state.setdefault("kti_report_history_session", [])
                st.session_state["kti_report_history_session"] = generated + st.session_state["kti_report_history_session"]
                st.session_state["kti_last_report_files"] = generated
                if all(item["persisted"] for item in generated):
                    st.success("Laporan dibuat dan riwayat tersimpan permanen pada database.")
                else:
                    st.success("Laporan dibuat. Riwayat tersimpan pada sesi aktif; konfigurasi GitHub diperlukan agar riwayat bertahan lintas sesi.")
            last_files = st.session_state.get("kti_last_report_files", [])
            if last_files:
                d1, d2 = st.columns(2)
                for col, fmt in zip((d1, d2), ("XLSX", "PDF")):
                    item = next((x for x in last_files if x["report_format"] == fmt), None)
                    if item:
                        col.download_button(f"Unduh {fmt}", item["file_bytes"], file_name=item["file_name"],
                                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" if fmt == "XLSX" else "application/pdf",
                                            width="stretch", key=f"download-{item['report_id']}")
    else:
        st.info("Ubah mode ke Analisis internal atau pilih hanya sumber yang memenuhi kriteria publikasi.")

metadata_expander(data["metadata"], sorted(used_ids))

st.divider()
st.subheader("Riwayat laporan", icon=":material/history:")
db_ok, db_message = database_status()
if db_ok:
    st.success("Riwayat tersimpan permanen pada branch data GitHub.")
else:
    st.info("Riwayat saat ini tersimpan selama sesi aplikasi. Untuk riwayat lintas sesi/perangkat, hubungkan PostgreSQL melalui DATABASE_URL. " + db_message)

persistent_history = load_report_history(limit=30)
session_history = st.session_state.get("kti_report_history_session", [])
seen = {x.get("report_id") for x in persistent_history}
history = persistent_history + [x for x in session_history if x.get("report_id") not in seen]
if history:
    history_table = pd.DataFrame([{k: item.get(k) for k in ["created_at", "report_title", "report_format", "data_classification", "period_scope", "region_scope", "row_count", "file_name"]} for item in history])
    st.dataframe(history_table.rename(columns={"created_at":"Waktu dibuat", "report_title":"Jenis laporan", "report_format":"Format", "data_classification":"Klasifikasi", "period_scope":"Periode", "region_scope":"Wilayah", "row_count":"Jumlah baris", "file_name":"Nama file"}), width="stretch", hide_index=True)
    st.caption("Riwayat GitHub dapat diunduh kembali. Riwayat sesi akan hilang ketika sesi berakhir atau aplikasi dimulai ulang.")
    for item in history[:10]:
        if item.get("file_bytes"):
            st.download_button(f"Unduh ulang · {item.get('file_name')}", item["file_bytes"], file_name=item.get("file_name", "laporan"),
                               mime="application/pdf" if item.get("report_format") == "PDF" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               key=f"history-{item.get('report_id')}")
else:
    st.caption("Belum ada laporan yang dibuat.")
