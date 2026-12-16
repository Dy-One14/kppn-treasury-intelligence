"""Safe, local-only inspection of a constrained IKPA Excel template."""
from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import zipfile

import openpyxl


MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 50 * 1024 * 1024
MAX_ARCHIVE_MEMBERS = 500
ALLOWED_SHEET_NAMES = {"Sheet", "Worksheet", "Data IKPA"}
REQUIRED_ROW_THREE = {"No", "Kode KPPN", "Kode BA", "Kode Satker", "Uraian Satker"}
REQUIRED_ROW_FOUR = {"Revisi DIPA", "Deviasi Halaman III DIPA", "Penyerapan Anggaran", "Capaian Output"}


@dataclass(frozen=True)
class ExcelValidationResult:
    valid: bool
    messages: list[str]
    sheet_name: str | None = None


def validate_ikpa_excel(contents: bytes, filename: str) -> ExcelValidationResult:
    """Validate bytes without executing macros, formulas, or uploaded code."""
    suffix = Path(filename).suffix.lower()
    if suffix != ".xlsx":
        return ExcelValidationResult(False, ["Hanya berkas .xlsx tanpa macro yang diterima."])
    if not contents or len(contents) > MAX_UPLOAD_BYTES:
        return ExcelValidationResult(False, ["Ukuran berkas kosong atau melewati batas 10 MB."])
    if not zipfile.is_zipfile(BytesIO(contents)):
        return ExcelValidationResult(False, ["Berkas bukan workbook XLSX yang valid."])
    try:
        with zipfile.ZipFile(BytesIO(contents)) as archive:
            members = archive.infolist()
            if len(members) > MAX_ARCHIVE_MEMBERS or sum(item.file_size for item in members) > MAX_UNCOMPRESSED_BYTES:
                return ExcelValidationResult(False, ["Arsip workbook melewati batas keamanan."])
            if any(item.filename.lower().endswith("vbaproject.bin") for item in members):
                return ExcelValidationResult(False, ["Workbook bermacro ditolak."])
        workbook = openpyxl.load_workbook(BytesIO(contents), read_only=True, data_only=True, keep_vba=False)
        sheet = workbook.active
        if sheet.title not in ALLOWED_SHEET_NAMES or len(workbook.sheetnames) != 1:
            return ExcelValidationResult(False, ["Nama atau jumlah worksheet tidak sesuai template yang diizinkan."], sheet.title)
        if sheet.max_row < 5 or sheet.max_column < 17:
            return ExcelValidationResult(False, ["Struktur template IKPA tidak lengkap."], sheet.title)
        row_three_values = [str(cell.value).strip() for cell in sheet[3] if cell.value is not None]
        row_four_values = [str(cell.value).strip() for cell in sheet[4] if cell.value is not None]
        if len(row_three_values) != len(set(row_three_values)) or len(row_four_values) != len(set(row_four_values)):
            return ExcelValidationResult(False, ["Header template duplikat tidak diizinkan."], sheet.title)
        row_three = set(row_three_values)
        row_four = set(row_four_values)
        missing = (REQUIRED_ROW_THREE - row_three) | (REQUIRED_ROW_FOUR - row_four)
        if missing:
            return ExcelValidationResult(False, [f"Header template tidak lengkap: {', '.join(sorted(missing))}."], sheet.title)
        for row in sheet.iter_rows(min_row=5, max_col=17, values_only=True):
            if not any(value is not None for value in row):
                continue
            for column_index in range(6, 17):
                value = row[column_index]
                if value is not None and not isinstance(value, (int, float)):
                    return ExcelValidationResult(False, ["Nilai indikator pada template harus berupa numerik atau kosong."], sheet.title)
        return ExcelValidationResult(True, ["Workbook sesuai struktur template dan tidak mengandung macro."], sheet.title)
    except (OSError, ValueError, zipfile.BadZipFile, openpyxl.utils.exceptions.InvalidFileException) as error:
        return ExcelValidationResult(False, [f"Workbook tidak dapat divalidasi: {error.__class__.__name__}." ])
