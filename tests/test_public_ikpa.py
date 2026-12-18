from pathlib import Path

import pandas as pd

from prototype.kppn_treasury.governance import is_publicly_reportable
from prototype.kppn_treasury.services import report_allowed

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "data" / "public"


def test_public_ikpa_has_49_unique_satkers_and_one_initial_period():
    satker = pd.read_csv(PUBLIC / "ikpa_satker_2026.csv", dtype={"kode_satker": str})
    assert len(satker) == 49
    assert satker["kode_satker"].nunique() == 49
    assert set(satker["period"]) == {"2026-08"}
    assert satker["data_classification"].eq("PUBLIC").all()
    assert satker["nilai_akhir"].between(0, 100).all()


def test_public_ikpa_indicators_have_343_records_and_seven_indicators_per_satker():
    scores = pd.read_csv(PUBLIC / "ikpa_scores.csv", dtype={"kode_satker": str})
    assert len(scores) == 49 * 7
    assert scores.groupby("kode_satker")["indicator"].nunique().eq(7).all()
    assert scores["score"].between(0, 100).all()
    assert scores["data_classification"].eq("PUBLIC").all()


def test_public_metadata_passes_public_export_gate():
    metadata = pd.read_csv(PUBLIC / "dataset_metadata.csv")
    frame = pd.read_csv(PUBLIC / "ikpa_scores.csv")
    assert is_publicly_reportable(metadata.iloc[0].to_dict())
    assert report_allowed(frame, metadata, public_only=True)


def test_historical_register_does_not_invent_scores_for_2022_to_2025():
    archive = pd.read_csv(PUBLIC / "ikpa_archive_register.csv")
    historical = archive[archive["year"].between(2022, 2025)]
    assert len(historical) == 4
    assert not historical["numeric_scores_available"].any()
