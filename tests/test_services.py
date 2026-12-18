from io import BytesIO
import zipfile

import openpyxl
import pandas as pd
import pytest

import prototype.kppn_treasury.services as services_module
from prototype.kppn_treasury.analytics import early_warning_declines, rank_satker_by_period
from prototype.kppn_treasury.excel_intake import validate_ikpa_excel
from prototype.kppn_treasury.governance import DataGovernanceError, most_restrictive_classification
from prototype.kppn_treasury.reference_data import apply_reference_mapping
from prototype.kppn_treasury.services import (
    aggregate_regions,
    dataframe_to_excel,
    dataframe_to_pdf,
    load_prototype_data,
    realization_percent,
    report_allowed,
    validate_dataset,
)


def test_budget_realization_calculation() -> None:
    assert realization_percent(25, 100) == 25.0


def test_zero_and_missing_budget_are_unavailable() -> None:
    assert realization_percent(25, 0) is None
    assert realization_percent(None, 100) is None


def test_dataset_classification_validation_rejects_missing_metadata() -> None:
    metadata = pd.DataFrame([{"dataset_id": "A"}])
    observations = pd.DataFrame([{"dataset_id": "A", "data_classification": "PUBLIC"}])
    with pytest.raises(DataGovernanceError):
        validate_dataset(metadata, observations)


def test_dataset_classification_validation_rejects_mismatch() -> None:
    metadata = pd.DataFrame([{ "dataset_id": "A", "dataset_name": "a", "data_classification": "PUBLIC", "data_source": "x", "reporting_period": "x", "indicator_definition": "x", "data_owner": "x", "validation_status": "Validated", "publication_status": "Published", "last_updated_at": "2026-01-01" }])
    observations = pd.DataFrame([{ "dataset_id": "A", "data_classification": "SIMULATED" }])
    with pytest.raises(DataGovernanceError):
        validate_dataset(metadata, observations)


def test_dataset_classification_validation_rejects_duplicate_dataset_metadata() -> None:
    metadata = pd.DataFrame([
        {"dataset_id": "A", "dataset_name": "a", "data_classification": "PUBLIC", "data_source": "x", "reporting_period": "x", "indicator_definition": "x", "data_owner": "x", "validation_status": "Validated", "publication_status": "Published", "last_updated_at": "2026-01-01"},
        {"dataset_id": "A", "dataset_name": "a", "data_classification": "PUBLIC", "data_source": "x", "reporting_period": "x", "indicator_definition": "x", "data_owner": "x", "validation_status": "Validated", "publication_status": "Published", "last_updated_at": "2026-01-01"},
    ])
    observations = pd.DataFrame([{ "dataset_id": "A", "data_classification": "PUBLIC" }])
    with pytest.raises(DataGovernanceError):
        validate_dataset(metadata, observations)


def test_mixed_source_classification_propagates_most_restrictive() -> None:
    assert most_restrictive_classification(["PUBLIC", "SIMULATED", "INTERNAL"]) == "INTERNAL"


def test_internal_and_simulated_data_are_excluded_from_public_reports() -> None:
    metadata = pd.DataFrame([{ "dataset_id": "A", "data_classification": "SIMULATED", "validation_status": "Validated", "publication_status": "Demo" }])
    data = pd.DataFrame([{ "dataset_id": "A", "data_classification": "SIMULATED" }])
    assert not report_allowed(data, metadata, public_only=True)


def test_internal_data_is_excluded_from_public_reports() -> None:
    metadata = pd.DataFrame([{ "dataset_id": "A", "data_classification": "INTERNAL", "validation_status": "Validated", "publication_status": "Published" }])
    data = pd.DataFrame([{ "dataset_id": "A", "data_classification": "INTERNAL" }])
    assert not report_allowed(data, metadata, public_only=True)


def test_validated_published_public_data_is_allowed_for_public_reports() -> None:
    metadata = pd.DataFrame([{ "dataset_id": "A", "data_classification": "PUBLIC", "validation_status": "Validated", "publication_status": "Published" }])
    data = pd.DataFrame([{ "dataset_id": "A", "data_classification": "PUBLIC" }])
    assert report_allowed(data, metadata, public_only=True)


def test_file_loader_keeps_public_and_internal_provenance_separate(tmp_path, monkeypatch) -> None:
    for classification, publication in (("PUBLIC", "Published"), ("INTERNAL", "Internal")):
        folder = tmp_path / classification.lower()
        folder.mkdir()
        identifier = f"{classification}-A"
        pd.DataFrame([{ "dataset_id": identifier, "dataset_name": "test", "data_classification": classification, "data_source": "test", "reporting_period": "2026-01", "indicator_definition": "test", "data_owner": "test", "validation_status": "Validated", "publication_status": publication, "last_updated_at": "2026-01-01" }]).to_csv(folder / "dataset_metadata.csv", index=False)
        pd.DataFrame([{ "dataset_id": identifier, "data_classification": classification, "period": "2026-01", "region": "R", "spending_classification": "B", "allocation": 100, "realization": 10 }]).to_csv(folder / "apbn_monthly.csv", index=False)
    monkeypatch.setattr(services_module, "DATA_DIR", tmp_path)
    result = services_module.load_prototype_data(["PUBLIC", "INTERNAL"])
    assert set(result["apbn"]["data_classification"]) == {"PUBLIC", "INTERNAL"}
    assert most_restrictive_classification(result["apbn"]["data_classification"]) == "INTERNAL"


def test_excel_export_is_a_real_workbook() -> None:
    content = dataframe_to_excel(pd.DataFrame({"x": [1]}), "Test", "SIMULATED")
    assert content[:2] == b"PK"


def test_pdf_export_is_a_pdf() -> None:
    content = dataframe_to_pdf(pd.DataFrame({"x": [1]}), "Test", "SIMULATED")
    assert content.startswith(b"%PDF")


def test_regional_aggregation_and_loaded_data() -> None:
    data = load_prototype_data()
    result = aggregate_regions(data["apbn"])
    assert set(result["region"]) == {"Kota Lubuk Linggau", "Kabupaten Musi Rawas", "Kabupaten Musi Rawas Utara"}
    assert result["realization_pct"].notna().all()


def test_ikpa_data_is_explicitly_illustrative() -> None:
    metadata = load_prototype_data()["metadata"]
    definition = metadata.loc[metadata.dataset_id == "SIM-IKPA-2026", "indicator_definition"].iloc[0]
    assert "Illustrative" in definition


def test_illustrative_ranking_and_decline_warning() -> None:
    observations = pd.DataFrame([
        {"period": "2026-05", "satker": "A", "region": "R", "indicator": "X", "score": 90, "data_classification": "SIMULATED"},
        {"period": "2026-06", "satker": "A", "region": "R", "indicator": "X", "score": 85, "data_classification": "SIMULATED"},
        {"period": "2026-06", "satker": "B", "region": "R", "indicator": "X", "score": 90, "data_classification": "SIMULATED"},
    ])
    ranking = rank_satker_by_period(observations)
    assert ranking.loc[(ranking.period == "2026-06") & (ranking.satker == "B"), "rank"].iloc[0] == 1
    assert early_warning_declines(observations).iloc[0].satker == "A"


def test_reference_mapping_normalizes_satker_codes() -> None:
    observations = pd.DataFrame({"satker": ["'001234"]})
    reference = pd.DataFrame({"Kode Satker": [1234], "Uraian Satker-SINGKAT": ["SATKER UJI"]})
    assert apply_reference_mapping(observations, reference).satker_short_name.iloc[0] == "SATKER UJI"


def test_excel_template_validation_rejects_macro_extension() -> None:
    assert not validate_ikpa_excel(b"content", "dangerous.xlsm").valid


def test_excel_template_validation_rejects_invalid_xlsx_content_and_macro_member() -> None:
    assert not validate_ikpa_excel(b"not a workbook", "invalid.xlsx").valid
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("xl/vbaProject.bin", b"macro")
    assert not validate_ikpa_excel(buffer.getvalue(), "macro-disguised.xlsx").valid


def test_excel_template_validation_accepts_constrained_template() -> None:
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    for col, value in enumerate(["No", "Kode KPPN", "Kode BA", "Kode Satker", "Uraian Satker"], start=1):
        sheet.cell(3, col, value)
    for col, value in enumerate(["Revisi DIPA", "Deviasi Halaman III DIPA", "Penyerapan Anggaran", "Capaian Output"], start=6):
        sheet.cell(4, col, value)
    for col in range(1, 6):
        sheet.cell(5, col, "sample")
    for col in range(6, 18):
        sheet.cell(5, col, 100)
    buffer = BytesIO()
    workbook.save(buffer)
    assert validate_ikpa_excel(buffer.getvalue(), "template.xlsx").valid


def test_excel_template_validation_rejects_unexpected_sheet() -> None:
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Unapproved"
    for col, value in enumerate(["No", "Kode KPPN", "Kode BA", "Kode Satker", "Uraian Satker"], start=1):
        sheet.cell(3, col, value)
    for col, value in enumerate(["Revisi DIPA", "Deviasi Halaman III DIPA", "Penyerapan Anggaran", "Capaian Output"], start=6):
        sheet.cell(4, col, value)
    for col in range(6, 18):
        sheet.cell(5, col, 100)
    buffer = BytesIO()
    workbook.save(buffer)
    assert not validate_ikpa_excel(buffer.getvalue(), "template.xlsx").valid


def test_excel_template_validation_rejects_duplicate_headers_and_non_numeric_values() -> None:
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    for col, value in enumerate(["No", "Kode KPPN", "Kode BA", "Kode Satker", "Uraian Satker", "No"], start=1):
        sheet.cell(3, col, value)
    for col, value in enumerate(["Revisi DIPA", "Deviasi Halaman III DIPA", "Penyerapan Anggaran", "Capaian Output"], start=6):
        sheet.cell(4, col, value)
    for col in range(6, 18):
        sheet.cell(5, col, "not-numeric")
    buffer = BytesIO()
    workbook.save(buffer)
    assert not validate_ikpa_excel(buffer.getvalue(), "template.xlsx").valid


def test_report_workbook_contains_separate_module_sheets() -> None:
    from prototype.kppn_treasury.reporting import build_report_workbook
    content = build_report_workbook(
        "Laporan Eksekutif", "SIMULATED", ["2026-06"], ["Wilayah A"],
        {"APBN": pd.DataFrame({"allocation": [100], "realization": [20]}),
         "IKPA": pd.DataFrame({"nilai_akhir": [95]})},
        pd.DataFrame(), {},
    )
    workbook = openpyxl.load_workbook(BytesIO(content), read_only=True)
    assert workbook.sheetnames == ["Ringkasan", "APBN", "IKPA"]


def test_report_pdf_contains_document_header() -> None:
    from prototype.kppn_treasury.reporting import build_report_pdf
    content = build_report_pdf("Laporan IKPA", "PUBLIC", ["2026-08"], [],
                               {"IKPA": pd.DataFrame({"satker": ["Satker A"], "nilai_akhir": [99]})},
                               pd.DataFrame(), {})
    assert content.startswith(b"%PDF")
