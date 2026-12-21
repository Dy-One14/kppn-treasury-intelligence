from __future__ import annotations

import hashlib
import hmac
import os
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from kppn_treasury.ikpa_intake import IKPAUploadError, parse_ikpa_satker_excel
from kppn_treasury.storage import github_status, load_saved_ikpa_batches, save_ikpa_batch
from kppn_treasury.ui import configure_page, render_hero

configure_page("Admin Data", data_classification="INTERNAL")
render_hero(
    "Administrasi Data",
    "Pusat kendali penerimaan, validasi, dan pengelolaan dataset resmi KPPN Lubuk Linggau.",
    "DATA GOVERNANCE · ADMINISTRATION",
)


def _admin_password() -> str | None:
    # An explicitly present (even empty) environment variable takes precedence.
    # This also makes fail-closed behavior deterministic in automated tests.
    if "ADMIN_PASSWORD" in os.environ:
        value = os.environ.get("ADMIN_PASSWORD", "")
        return str(value) if value else None
    try:
        value = st.secrets.get("ADMIN_PASSWORD")
        return str(value) if value else None
    except Exception:
        return None


def _excel_preview(satker: pd.DataFrame, scores: pd.DataFrame, filename: str, period: str) -> bytes:
    from io import BytesIO
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        satker.to_excel(writer, sheet_name="Data Satker", index=False)
        if not scores.empty:
            scores.to_excel(writer, sheet_name="Rincian Indikator", index=False)
        pd.DataFrame({"Informasi": ["Sumber", "Periode", "Klasifikasi", "Catatan"], "Nilai": [filename, period, "PUBLIC", "Hasil validasi; bukan pengganti dokumen sumber."]}).to_excel(writer, sheet_name="Metadata", index=False)
    return output.getvalue()


def _authenticated() -> bool:
    password = _admin_password()
    if not password:
        st.error("ADMIN_PASSWORD belum dikonfigurasi. Akses administrator dinonaktifkan sampai secret tersedia.")
        st.code('ADMIN_PASSWORD = "ganti-dengan-password-kuat"', language="toml")
        st.markdown(
            "**Lokal:** buat file `.streamlit/secrets.toml` di root project. "
            "**Streamlit Community Cloud:** buka *Manage app → Settings → Secrets*. "
            "Jangan menyimpan `secrets.toml` ke GitHub."
        )
        return False
    if st.session_state.get("admin_authenticated", False):
        return True
    attempts = int(st.session_state.get("admin_attempts", 0))
    if attempts >= 5:
        st.error("Batas percobaan login tercapai pada sesi ini. Muat ulang sesi untuk mencoba kembali.")
        return False
    with st.container(border=True):
        st.subheader("Autentikasi administrator")
        st.caption("Halaman ini hanya untuk petugas yang diberi kewenangan mengelola data.")
        entered = st.text_input("Password admin", type="password", key="admin-password")
        if st.button("Masuk ke Admin Data", type="primary", use_container_width=True):
            if hmac.compare_digest(hashlib.sha256(entered.encode()).digest(), hashlib.sha256(password.encode()).digest()):
                st.session_state.admin_authenticated = True
                st.session_state.admin_attempts = 0
                st.rerun()
            st.session_state.admin_attempts = attempts + 1
            st.error("Password tidak sesuai.")
    return False


if _authenticated():
    ready, db_message = github_status()
    col_status, col_exit = st.columns([4, 1])
    with col_status:
        if ready:
            st.success("GitHub terhubung · penyimpanan permanen aktif")
        else:
            st.warning("Mode pratinjau · " + db_message)
    with col_exit:
        if st.button("Keluar", use_container_width=True):
            st.session_state.admin_authenticated = False
            st.session_state.admin_attempts = 0
            st.rerun()

    tab_overview, tab_upload, tab_history, tab_brand = st.tabs(
        ["Ringkasan", "Impor Excel IKPA", "Riwayat & dataset", "Identitas aplikasi"]
    )

    with tab_overview:
        st.subheader("Pusat administrasi dataset")
        saved = load_saved_ikpa_batches()
        a, b, c = st.columns(3)
        a.metric("Satker tersimpan", f"{saved['kode_satker'].nunique():,}" if not saved.empty else "0")
        b.metric("Periode tersedia", f"{saved['period'].nunique():,}" if not saved.empty else "0")
        c.metric("Status penyimpanan", "Aktif" if ready else "Pratinjau")
        st.caption("Kelola data sumber melalui alur impor → validasi → persetujuan → penyimpanan. Data yang sudah tersimpan akan menjadi sumber periode terkait pada modul IKPA.")
        st.markdown("#### Alur pengelolaan data")
        st.markdown(
            "1. **Impor** — unggah workbook IKPA per satker berformat `.xlsx`.\n"
            "2. **Validasi** — sistem memeriksa struktur, periode, kode satker, duplikasi, dan rentang nilai.\n"
            "3. **Tinjau** — periksa ringkasan dan sampel data sebelum menyimpan.\n"
            "4. **Simpan** — batch disimpan ke branch data GitHub dan digunakan sebagai sumber data IKPA periode terkait."
        )
        st.info(
            "Format yang saat ini didukung otomatis adalah workbook **Indikator Pelaksanaan Anggaran Satker** "
            "dengan sheet `Data` dan 14 kolom standar. Laporan IKPA agregat KPPN tahunan (format satu baris KPPN) "
            "belum diimpor ke tabel satker agar tidak tercampur dengan data per satker."
        )
        st.markdown("#### Ketentuan keamanan")
        st.warning(
            "Unggah hanya file yang telah mendapat otorisasi untuk disimpan pada aplikasi ini. "
            "Jangan unggah data INTERNAL/RAHASIA ke aplikasi yang dapat diakses publik. "
            "Klasifikasi batch yang diimpor melalui alur ini adalah PUBLIC dan memerlukan persetujuan eksplisit."
        )

    with tab_upload:
        st.subheader("Impor workbook IKPA per satker")
        st.caption("Sumber asli dipertahankan; sistem menormalisasi kolom untuk kebutuhan dashboard dan pelaporan.")
        left, right = st.columns(2)
        with left:
            year = st.number_input("Tahun laporan", min_value=2020, max_value=2100, value=date.today().year, step=1)
        with right:
            month_names = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
            month = st.selectbox("Periode pada workbook", list(range(1, 13)), index=max(0, date.today().month - 1),
                                 format_func=lambda value: f"{value:02d} — {month_names[value - 1]}")
        uploaded = st.file_uploader(
            "Pilih file Excel asli (.xlsx)", type=["xlsx"], max_upload_size=10,
            help="Workbook harus memiliki sheet Data dan kolom standar IKPA per satker.",
            key="ikpa-admin-upload-v2",
        )
        if uploaded is not None:
            file_bytes = uploaded.getvalue()
            try:
                satker, scores = parse_ikpa_satker_excel(file_bytes, uploaded.name, int(year), int(month))
                digest = hashlib.sha256(file_bytes).hexdigest()
                period = f"{int(year):04d}-{int(month):02d}"
                st.session_state["ikpa_upload_preview"] = {
                    "satker": satker, "scores": scores, "filename": uploaded.name,
                    "period": period, "sha": digest,
                }
                st.success("Validasi struktur dan nilai berhasil.")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Jumlah satker", f"{len(satker):,}")
                m2.metric("Indikator", "7")
                m3.metric("Rata-rata nilai akhir", f"{satker['nilai_akhir'].mean():.2f}")
                m4.metric("Periode", period)
                st.caption(f"File: {uploaded.name} · SHA-256: `{digest[:16]}…` · Klasifikasi: PUBLIC")
                st.markdown("**Pratinjau data hasil validasi**")
                st.dataframe(satker.head(15), use_container_width=True, hide_index=True)
                with st.expander("Lihat seluruh baris dan nilai indikator"):
                    st.dataframe(satker, use_container_width=True, hide_index=True)
                    st.dataframe(scores, use_container_width=True, hide_index=True)
                confirm = st.checkbox(
                    "Saya telah memeriksa sumber dan isi workbook serta memastikan data ini boleh disimpan dan ditampilkan sebagai data PUBLIC.",
                    key=f"confirm-{digest[:12]}",
                )
                batch_id = f"IKPA-{period}-{digest[:10]}"
                if not ready:
                    st.info("Hubungkan GitHub melalui GITHUB_TOKEN dan GITHUB_REPOSITORY di Streamlit Secrets serta siapkan branch data.")
                if st.button("Validasi final & simpan batch", type="primary", disabled=not (confirm and ready), use_container_width=True):
                    try:
                        save_ikpa_batch(batch_id, uploaded.name, period, satker)
                        st.success(f"Batch {batch_id} berhasil disimpan. Dashboard IKPA akan memuat data terbaru untuk periode ini.")
                        st.session_state.pop("ikpa_upload_preview", None)
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Penyimpanan gagal ({exc.__class__.__name__}). Periksa koneksi dan hak akses database.")
                st.download_button(
                    "Unduh hasil normalisasi (Excel)",
                    _excel_preview(satker, scores, uploaded.name, period),
                    file_name=f"ikpa_satker_{period}_hasil_validasi.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            except IKPAUploadError as exc:
                st.session_state.pop("ikpa_upload_preview", None)
                st.error(str(exc))
            except Exception as exc:
                st.session_state.pop("ikpa_upload_preview", None)
                st.error(f"Workbook tidak dapat diproses ({exc.__class__.__name__}). Periksa format file.")
        else:
            st.info("Pilih workbook Excel untuk memulai validasi. Belum ada data yang diubah sebelum tombol simpan ditekan.")

    with tab_history:
        st.subheader("Dataset IKPA yang tersimpan")
        batches = load_saved_ikpa_batches()
        if batches.empty:
            st.info("Belum ada batch IKPA tambahan yang tersimpan di branch data GitHub.")
        else:
            summary = batches.groupby(["period", "dataset_id"], as_index=False).agg(
                jumlah_satker=("kode_satker", "nunique"),
                rata_rata_nilai_akhir=("nilai_akhir", "mean"),
                jumlah_indikator=("kode_satker", "size"),
            )
            st.dataframe(summary, use_container_width=True, hide_index=True)
            selected_period = st.selectbox("Lihat rincian periode", sorted(batches["period"].unique(), reverse=True))
            detail = batches[batches["period"] == selected_period]
            st.dataframe(detail, use_container_width=True, hide_index=True)
            st.download_button(
                "Unduh dataset periode ini (Excel)", _excel_preview(detail, pd.DataFrame(), "GitHub", selected_period),
                file_name=f"ikpa_satker_{selected_period}_database.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            st.caption("Batch terbaru untuk periode yang sama menjadi sumber aktif pada dashboard; seluruh versi tetap tersimpan dalam riwayat Git.")

    with tab_brand:
        st.subheader("Identitas visual aplikasi")
        root = Path(__file__).resolve().parents[1]
        assets = root / "assets"
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**Logo KPPN Treasury Intelligence**")
            st.image(str(assets / "logo-kti.png"), width=112)
        with col_b:
            st.markdown("**Logo KPPN Lubuk Linggau**")
            official_logo = assets / "logo-kppn-lubuk-linggau.webp"
            if official_logo.exists():
                st.image(str(official_logo), width=190)
            else:
                st.info("Logo KPPN belum tersedia.")
        photo = assets / "kppn-lubuk-linggau-building.webp"
        if photo.exists():
            st.markdown("**Foto gedung KPPN**")
            st.image(str(photo), use_container_width=True)
        st.caption("Logo ditampilkan dengan rasio asli dan batas ukuran agar identitas instansi tetap proporsional. Pembaruan aset pada hosting dilakukan melalui repository dan deployment.")


