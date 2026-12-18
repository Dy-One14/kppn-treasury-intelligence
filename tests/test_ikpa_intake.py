from pathlib import Path

import pandas as pd
import pytest

from prototype.kppn_treasury.ikpa_intake import IKPAUploadError, parse_ikpa_satker_excel

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("/mnt/data/Indikator Pelaksanaan Anggaran Satker_2026-09-24 08-29(4).xlsx")


def test_supplied_lubuk_linggau_workbook_parses_49_satkers_and_343_indicators():
    if not SOURCE.exists():
        pytest.skip("Workbook sumber tidak tersedia pada environment pengujian.")
    satker, scores = parse_ikpa_satker_excel(SOURCE.read_bytes(), SOURCE.name, 2026, 8)
    assert len(satker) == 49
    assert satker["kode_satker"].nunique() == 49
    assert len(scores) == 49 * 7
    assert satker["nilai_akhir"].between(0, 100).all()
    assert abs(satker["nilai_akhir"].mean() - 95.7734693877551) < 1e-9


def test_parser_rejects_non_xlsx_and_invalid_bytes():
    with pytest.raises(IKPAUploadError):
        parse_ikpa_satker_excel(b"not excel", "file.xls", 2026, 8)
    with pytest.raises(IKPAUploadError):
        parse_ikpa_satker_excel(b"not excel", "file.xlsx", 2026, 8)


def test_parser_rejects_selected_month_that_does_not_match_workbook():
    if not SOURCE.exists():
        pytest.skip("Workbook sumber tidak tersedia pada environment pengujian.")
    with pytest.raises(IKPAUploadError, match="Periode pada workbook"):
        parse_ikpa_satker_excel(SOURCE.read_bytes(), SOURCE.name, 2026, 7)
