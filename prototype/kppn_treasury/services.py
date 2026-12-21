from __future__ import annotations

from io import BytesIO
import os
from pathlib import Path
from typing import Iterable

import pandas as pd

from .governance import (
    DataGovernanceError,
    REQUIRED_METADATA,
    VALID_CLASSIFICATIONS,
    VALID_VALIDATION_STATUSES,
    is_publicly_reportable,
    most_restrictive_classification,
)

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"


def realization_percent(realization: float | int | None, allocation: float | int | None) -> float | None:
    """Safely calculate realization as a percentage; none/zero denominators are unavailable."""
    if allocation is None or realization is None or pd.isna(allocation) or pd.isna(realization) or allocation == 0:
        return None
    return float(realization) / float(allocation) * 100


def validate_dataset(metadata: pd.DataFrame, observations: pd.DataFrame) -> None:
    missing = REQUIRED_METADATA - set(metadata.columns)
    if missing:
        raise DataGovernanceError(f"Metadata wajib tidak lengkap: {', '.join(sorted(missing))}.")
    if metadata.empty or observations.empty:
        raise DataGovernanceError("Metadata atau observasi kosong.")
    if metadata["dataset_id"].duplicated().any():
        raise DataGovernanceError("dataset_id metadata harus unik.")
    if metadata[list(REQUIRED_METADATA)].isna().any().any():
        raise DataGovernanceError("Metadata wajib tidak boleh kosong.")
    if not set(metadata["data_classification"]).issubset(VALID_CLASSIFICATIONS):
        raise DataGovernanceError("Klasifikasi metadata tidak valid.")
    if not set(metadata["validation_status"]).issubset(VALID_VALIDATION_STATUSES):
        raise DataGovernanceError("Status validasi metadata tidak valid.")
    if {"dataset_id", "data_classification"} - set(observations.columns):
        raise DataGovernanceError("Observasi wajib memuat dataset_id dan data_classification.")
    joined = observations[["dataset_id", "data_classification"]].merge(
        metadata[["dataset_id", "data_classification"]], on="dataset_id", how="left", suffixes=("_record", "_meta")
    )
    if joined["data_classification_meta"].isna().any():
        raise DataGovernanceError("Observasi mengacu pada dataset tanpa metadata.")
    if (joined["data_classification_record"] != joined["data_classification_meta"]).any():
        raise DataGovernanceError("Klasifikasi observasi tidak sesuai metadata dataset.")


def load_prototype_data(include_classifications: Iterable[str] | None = None) -> dict[str, pd.DataFrame]:
    """Load only explicit local classifications; never implicitly blend directories."""
    if include_classifications is None:
        configured = os.getenv("KPPN_ALLOWED_CLASSIFICATIONS", "SIMULATED")
        include_classifications = [item.strip().upper() for item in configured.split(",") if item.strip()]
    requested = set(include_classifications)
    if not requested.issubset(VALID_CLASSIFICATIONS):
        raise DataGovernanceError("Klasifikasi permintaan tidak valid.")
    frames: dict[str, list[pd.DataFrame]] = {"metadata": [], "apbn": [], "ikpa": [], "fiscal": []}
    directory_by_classification = {"PUBLIC": "public", "INTERNAL": "internal", "SIMULATED": "simulated"}
    for classification in requested:
        folder = DATA_DIR / directory_by_classification[classification]
        metadata_path = folder / "dataset_metadata.csv"
        if not metadata_path.exists():
            continue
        metadata = pd.read_csv(metadata_path)
        frames["metadata"].append(metadata)
        for key, filename in (("apbn", "apbn_monthly.csv"), ("ikpa", "ikpa_scores.csv"), ("fiscal", "fiscal_monthly.csv")):
            path = folder / filename
            if path.exists():
                observations = pd.read_csv(path)
                validate_dataset(metadata, observations)
                frames[key].append(observations)
    return {key: pd.concat(value, ignore_index=True) if value else pd.DataFrame() for key, value in frames.items()}


def filter_frame(frame: pd.DataFrame, periods: Iterable[str] | None = None, regions: Iterable[str] | None = None,
                 classifications: Iterable[str] | None = None) -> pd.DataFrame:
    result = frame.copy()
    if periods is not None and "period" in result:
        result = result[result["period"].isin(periods)]
    if regions is not None and "region" in result:
        result = result[result["region"].isin(regions)]
    if classifications is not None and "data_classification" in result:
        result = result[result["data_classification"].isin(classifications)]
    return result


def summarize_apbn(apbn: pd.DataFrame) -> dict[str, float | None]:
    if apbn.empty:
        return {"allocation": None, "realization": None, "remaining": None, "realization_pct": None}
    allocation = float(apbn["allocation"].sum())
    realization = float(apbn["realization"].sum())
    return {"allocation": allocation, "realization": realization, "remaining": allocation - realization,
            "realization_pct": realization_percent(realization, allocation)}


def summarize_apbn_snapshot(apbn: pd.DataFrame) -> dict[str, float | None]:
    """Summarize monthly-flow realization against the latest selected allocation snapshot.

    The prototype's APBN allocation is repeated as a monthly snapshot, while
    realization is stored as a monthly flow. Summing allocation across months
    would therefore double-count the budget.
    """
    if apbn.empty:
        return {"allocation": None, "realization": None, "remaining": None, "realization_pct": None}
    latest_period = apbn["period"].astype(str).max()
    latest_snapshot = apbn[apbn["period"].astype(str) == latest_period]
    allocation = float(latest_snapshot["allocation"].sum())
    realization = float(apbn["realization"].sum())
    return {
        "allocation": allocation,
        "realization": realization,
        "remaining": allocation - realization,
        "realization_pct": realization_percent(realization, allocation),
    }


def aggregate_regions(apbn: pd.DataFrame) -> pd.DataFrame:
    if apbn.empty:
        return pd.DataFrame(columns=["region", "allocation", "realization", "remaining", "realization_pct", "data_classification"])
    result = apbn.groupby("region", as_index=False).agg(
        allocation=("allocation", "sum"), realization=("realization", "sum"),
        data_classification=("data_classification", most_restrictive_classification),
    )
    result["remaining"] = result["allocation"] - result["realization"]
    result["realization_pct"] = result.apply(lambda row: realization_percent(row.realization, row.allocation), axis=1)
    return result


def ikpa_summary(ikpa: pd.DataFrame) -> pd.DataFrame:
    if ikpa.empty:
        return pd.DataFrame(columns=["satker", "region", "illustrative_ikpa_score", "data_classification"])
    return ikpa.groupby(["satker", "region"], as_index=False).agg(
        illustrative_ikpa_score=("score", "mean"),
        data_classification=("data_classification", most_restrictive_classification),
    ).sort_values("illustrative_ikpa_score", ascending=False)


def report_allowed(frame: pd.DataFrame, metadata: pd.DataFrame, public_only: bool) -> bool:
    if frame.empty:
        return False
    classification = most_restrictive_classification(frame["data_classification"].dropna())
    if not public_only:
        return True
    if classification != "PUBLIC":
        return False
    rows = metadata[metadata["dataset_id"].isin(frame["dataset_id"].unique())]
    return not rows.empty and all(is_publicly_reportable(row) for row in rows.to_dict("records"))


def dataframe_to_excel(frame: pd.DataFrame, title: str, classification: str) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        pd.DataFrame({"Keterangan": ["KPPN Treasury Intelligence", f"Klasifikasi hasil: {classification}", "Sumber, periode, dan klasifikasi mengikuti metadata dataset."]}).to_excel(writer, sheet_name="Informasi", index=False)
        frame.to_excel(writer, sheet_name="Data", index=False)
    return output.getvalue()


def dataframe_to_pdf(frame: pd.DataFrame, title: str, classification: str) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    output = BytesIO()
    styles = getSampleStyleSheet()
    content = [Paragraph("KPPN Treasury Intelligence", styles["Title"]),
               Paragraph(title, styles["Heading2"]),
               Paragraph(f"Klasifikasi hasil: {classification}. Sumber, periode, dan klasifikasi mengikuti metadata dataset.", styles["BodyText"]), Spacer(1, 10)]
    preview = frame.head(25).copy().fillna("Tidak tersedia")
    values = [list(preview.columns)] + [[str(cell)[:32] for cell in row] for row in preview.itertuples(index=False, name=None)]
    table = Table(values, repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B2E59")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                               ("GRID", (0, 0), (-1, -1), 0.25, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), 7)]))
    content.append(table)
    SimpleDocTemplate(output, pagesize=landscape(letter), leftMargin=24, rightMargin=24, topMargin=24, bottomMargin=24).build(content)
    return output.getvalue()
