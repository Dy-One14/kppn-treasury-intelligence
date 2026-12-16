"""Illustrative IKPA analytics. These helpers do not implement official IKPA rules."""
from __future__ import annotations

import pandas as pd

from .governance import most_restrictive_classification


def rank_satker_by_period(ikpa: pd.DataFrame) -> pd.DataFrame:
    """Rank satker by mean supplied score within each supplied period."""
    if ikpa.empty:
        return pd.DataFrame(columns=["period", "satker", "region", "illustrative_score", "rank", "data_classification"])
    ranking = ikpa.groupby(["period", "satker", "region"], as_index=False).agg(
        illustrative_score=("score", "mean"),
        data_classification=("data_classification", most_restrictive_classification),
    )
    ranking["rank"] = ranking.groupby("period")["illustrative_score"].rank(ascending=False, method="dense").astype("Int64")
    return ranking.sort_values(["period", "rank", "satker"])


def indicator_distribution(ikpa: pd.DataFrame) -> pd.DataFrame:
    if ikpa.empty:
        return pd.DataFrame(columns=["indicator", "mean_score", "min_score", "max_score", "observations"])
    return ikpa.groupby("indicator", as_index=False).agg(
        mean_score=("score", "mean"), min_score=("score", "min"), max_score=("score", "max"), observations=("score", "size")
    ).sort_values("mean_score")


def early_warning_declines(ikpa: pd.DataFrame, threshold: float = 0.0) -> pd.DataFrame:
    """Flag supplied score declines across the last two chronological periods per satker/indicator.

    Period strings must sort chronologically (the supplied prototype uses YYYY-MM).
    This is a demonstration alert, not a policy or official IKPA determination.
    """
    required = {"period", "satker", "indicator", "score"}
    if ikpa.empty or not required.issubset(ikpa.columns):
        return pd.DataFrame(columns=["satker", "indicator", "previous_score", "current_score", "change"])
    ordered = ikpa.sort_values("period")
    rows: list[dict[str, object]] = []
    for (satker, indicator), group in ordered.groupby(["satker", "indicator"]):
        tail = group.dropna(subset=["score"]).tail(2)
        if len(tail) != 2:
            continue
        previous, current = tail.iloc[0], tail.iloc[1]
        change = float(current.score) - float(previous.score)
        if change < -abs(threshold):
            rows.append({"satker": satker, "indicator": indicator, "previous_period": previous.period,
                         "current_period": current.period, "previous_score": previous.score,
                         "current_score": current.score, "change": change})
    return pd.DataFrame(rows).sort_values("change") if rows else pd.DataFrame(columns=["satker", "indicator", "previous_period", "current_period", "previous_score", "current_score", "change"])
