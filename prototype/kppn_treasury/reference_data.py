from __future__ import annotations

import pandas as pd

REFERENCE_COLUMNS = {"Kode Satker", "Uraian Satker-SINGKAT"}


def normalize_satker_code(value: object) -> str:
    digits = "".join(character for character in str(value) if character.isdigit())
    return digits.zfill(6)[-6:] if digits else ""


def apply_reference_mapping(observations: pd.DataFrame, reference: pd.DataFrame) -> pd.DataFrame:
    """Attach a short satker name from a validated, local reference table."""
    if not REFERENCE_COLUMNS.issubset(reference.columns):
        missing = REFERENCE_COLUMNS - set(reference.columns)
        raise ValueError(f"Kolom referensi wajib hilang: {', '.join(sorted(missing))}.")
    if "satker" not in observations.columns:
        raise ValueError("Observasi wajib memuat kolom satker.")
    ref = reference[["Kode Satker", "Uraian Satker-SINGKAT"]].copy()
    ref["_key"] = ref["Kode Satker"].map(normalize_satker_code)
    ref = ref.drop_duplicates("_key")
    result = observations.copy()
    result["_key"] = result["satker"].map(normalize_satker_code)
    result = result.merge(ref[["_key", "Uraian Satker-SINGKAT"]], on="_key", how="left").drop(columns="_key")
    return result.rename(columns={"Uraian Satker-SINGKAT": "satker_short_name"})
