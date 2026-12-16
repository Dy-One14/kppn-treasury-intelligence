from __future__ import annotations

from collections.abc import Iterable

CLASSIFICATION_RANK = {"PUBLIC": 0, "SIMULATED": 1, "INTERNAL": 2}
VALID_CLASSIFICATIONS = set(CLASSIFICATION_RANK)
VALID_VALIDATION_STATUSES = {"Draft", "In Review", "Validated", "Rejected"}
REQUIRED_METADATA = {
    "dataset_id", "dataset_name", "data_classification", "data_source",
    "reporting_period", "indicator_definition", "data_owner",
    "validation_status", "publication_status", "last_updated_at",
}


class DataGovernanceError(ValueError):
    """Raised when a dataset breaches the prototype's governance contract."""


def most_restrictive_classification(classifications: Iterable[str]) -> str:
    values = set(classifications)
    if not values or not values.issubset(VALID_CLASSIFICATIONS):
        raise DataGovernanceError("Klasifikasi data hilang atau tidak valid.")
    return max(values, key=CLASSIFICATION_RANK.__getitem__)


def is_publicly_reportable(metadata_row: dict[str, object]) -> bool:
    return (
        metadata_row.get("data_classification") == "PUBLIC"
        and metadata_row.get("validation_status") == "Validated"
        and metadata_row.get("publication_status") == "Published"
    )
