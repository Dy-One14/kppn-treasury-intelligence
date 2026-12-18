from __future__ import annotations

from io import BytesIO
from pathlib import Path
import zipfile

import pandas as pd

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 50 * 1024 * 1024
INDICATOR_COLUMNS = [
    "Revisi DIPA",
    "Deviasi Halaman III DIPA",
    "Penyerapan Anggaran",
    "Belanja Kontraktual",
    "Penyelesaian Tagihan",
    "Pengelolaan UP dan TUP",
    "Capaian Output",
]
REQUIRED_COLUMNS = [
    "NO", "Periode", "Kode BA", "Kode Satker", "Uraian Satker",
    *INDICATOR_COLUMNS, "Dispensasi SPM (Pengurangan)", "Nilai Akhir",
]


class IKPAUploadError(ValueError):
    pass


def _number(value: object, column: str) -> float:
    if value is None or pd.isna(value) or str(value).strip() == "":
        raise IKPAUploadError(f"Nilai pada kolom {column} tidak boleh kosong.")
    if isinstance(value, (int, float)):
        result = float(value)
    else:
        raw = str(value).strip().replace(" ", "")
        if "," in raw:
            raw = raw.replace(".", "").replace(",", ".")
        result = float(raw)
    return result


def parse_ikpa_satker_excel(contents: bytes, filename: str, year: int, month: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Parse the supplied KPPN Lubuk Linggau per-satker workbook; preserve source values."""
    if Path(filename).suffix.lower() != ".xlsx":
        raise IKPAUploadError("Hanya workbook .xlsx yang diterima.")
    if not contents or len(contents) > MAX_UPLOAD_BYTES:
        raise IKPAUploadError("Berkas kosong atau melebihi batas 10 MB.")
    if not zipfile.is_zipfile(BytesIO(contents)):
        raise IKPAUploadError("Berkas bukan workbook XLSX yang valid.")
    try:
        with zipfile.ZipFile(BytesIO(contents)) as archive:
            infos = archive.infolist()
            if len(infos) > 500 or sum(item.file_size for item in infos) > MAX_UNCOMPRESSED_BYTES:
                raise IKPAUploadError("Workbook melewati batas ukuran ekstraksi.")
            if any(item.filename.lower().endswith("vbaproject.bin") for item in infos):
                raise IKPAUploadError("Workbook bermacro tidak diterima.")
        raw = pd.read_excel(BytesIO(contents), sheet_name="Data", dtype=str, engine="openpyxl")
    except IKPAUploadError:
        raise
    except Exception as exc:
        raise IKPAUploadError("Sheet Data tidak dapat dibaca. Pastikan format workbook sesuai.") from exc

    raw.columns = [str(column).strip() for column in raw.columns]
    missing = [column for column in REQUIRED_COLUMNS if column not in raw.columns]
    if missing:
        raise IKPAUploadError("Kolom wajib tidak ditemukan: " + ", ".join(missing))
    raw = raw.dropna(how="all").copy()
    source_periods = raw["Periode"].fillna("").astype(str).str.replace(r"\.0$", "", regex=True).str.strip().str.zfill(2).unique()
    if len(source_periods) != 1 or source_periods[0] != f"{int(month):02d}":
        raise IKPAUploadError("Periode pada workbook tidak sama dengan bulan laporan yang dipilih.")
    raw["Kode BA"] = raw["Kode BA"].fillna("").astype(str).str.replace(r"\.0$", "", regex=True).str.strip().str.zfill(3)
    raw["Kode Satker"] = raw["Kode Satker"].fillna("").astype(str).str.replace(r"\.0$", "", regex=True).str.strip().str.zfill(6)
    raw["Uraian Satker"] = raw["Uraian Satker"].fillna("").astype(str).str.strip()
    if raw["Kode Satker"].eq("").any() or raw["Uraian Satker"].eq("").any():
        raise IKPAUploadError("Kode satker dan uraian satker wajib terisi.")
    if raw["Kode Satker"].duplicated().any():
        duplicates = raw.loc[raw["Kode Satker"].duplicated(), "Kode Satker"].tolist()
        raise IKPAUploadError("Kode satker duplikat: " + ", ".join(duplicates[:10]))
    for column in [*INDICATOR_COLUMNS, "Dispensasi SPM (Pengurangan)", "Nilai Akhir"]:
        try:
            raw[column] = raw[column].map(lambda value: _number(value, column))
        except (ValueError, TypeError) as exc:
            if isinstance(exc, IKPAUploadError):
                raise
            raise IKPAUploadError(f"Kolom {column} mengandung nilai non-numerik.") from exc
    for column in [*INDICATOR_COLUMNS, "Nilai Akhir"]:
        if not raw[column].between(0, 100).all():
            raise IKPAUploadError(f"Nilai {column} harus berada pada rentang 0–100.")
    if (raw["Dispensasi SPM (Pengurangan)"] < 0).any():
        raise IKPAUploadError("Pengurangan Dispensasi SPM tidak boleh negatif.")

    period = f"{int(year):04d}-{int(month):02d}"
    dataset_id = f"PUB-IKPA-LLG-{period}"
    satker = pd.DataFrame({
        "dataset_id": dataset_id,
        "data_classification": "PUBLIC",
        "period": period,
        "region": "Wilayah kerja KPPN Lubuk Linggau",
        "kode_ba": raw["Kode BA"],
        "kode_satker": raw["Kode Satker"],
        "satker": raw["Uraian Satker"],
        "nilai_akhir": raw["Nilai Akhir"],
        "dispensasi_spm_pengurangan": raw["Dispensasi SPM (Pengurangan)"],
    })
    for column in INDICATOR_COLUMNS:
        satker[column] = raw[column].to_numpy()
    scores = satker[["dataset_id", "data_classification", "period", "region", "kode_ba", "kode_satker", "satker", "nilai_akhir", *INDICATOR_COLUMNS]].melt(
        id_vars=["dataset_id", "data_classification", "period", "region", "kode_ba", "kode_satker", "satker", "nilai_akhir"],
        value_vars=INDICATOR_COLUMNS,
        var_name="indicator",
        value_name="score",
    )
    return satker, scores
