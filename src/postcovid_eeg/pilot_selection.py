"""Pilot-subject selection for the Phase 2 raw-data smoke test."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.config import load_yaml, resolve_project_path


def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def _subject_has_file(dataset: str, subject_id: str, table_name: str) -> bool:
    path = resolve_project_path(f"results/tables/{dataset}_{table_name}.csv")
    frame = _read_csv(path)
    if frame.empty or "relative_path" not in frame:
        return False
    token = f"{subject_id}/"
    return frame["relative_path"].astype(str).str.contains(token, regex=False).any()


def _selection_frame(dataset: str) -> pd.DataFrame:
    path = resolve_project_path(f"results/tables/{dataset}_harmonized_metadata_preliminary.csv")
    frame = _read_csv(path)
    if frame.empty:
        return pd.DataFrame()
    for column in ["subject_id", "group_original"]:
        if column not in frame:
            frame[column] = pd.NA
    frame["metadata_available"] = frame["subject_id"].notna()
    frame["events_available"] = [
        _subject_has_file(dataset, str(subject), "events_summary")
        for subject in frame["subject_id"]
    ]
    frame["channels_available"] = [
        _subject_has_file(dataset, str(subject), "channels_summary")
        for subject in frame["subject_id"]
    ]
    frame["selection_score"] = (
        frame["metadata_available"].astype(int)
        + frame["events_available"].astype(int)
        + frame["channels_available"].astype(int)
        + frame["group_original"].notna().astype(int)
    )
    return frame.sort_values(
        ["selection_score", "subject_id"], ascending=[False, True], kind="stable"
    )


def _balanced_subjects(frame: pd.DataFrame, balance_by: str, total: int) -> pd.DataFrame:
    if frame.empty:
        return frame
    if balance_by not in frame or frame[balance_by].dropna().empty:
        return frame.head(total)

    groups = []
    for _, group in frame.groupby(frame[balance_by].fillna("missing"), sort=True):
        groups.append(group.sort_values(["selection_score", "subject_id"], ascending=[False, True]))

    chosen_indices: list[Any] = []
    round_index = 0
    while len(chosen_indices) < total:
        added = False
        for group in groups:
            if round_index < len(group) and len(chosen_indices) < total:
                chosen_indices.append(group.index[round_index])
                added = True
        if not added:
            break
        round_index += 1
    return frame.loc[chosen_indices]


def select_pilot_subjects(
    dataset: str = "all",
    config_path: str | Path = "config/raw_pilot.yaml",
) -> pd.DataFrame:
    """Select a tiny, balanced pilot set from Phase 1 harmonized metadata."""

    config = load_yaml(resolve_project_path(config_path))
    dataset_config = config.get("dataset_pilot_selection", {})
    datasets = sorted(dataset_config) if dataset == "all" else [dataset]
    rows = []

    for accession in datasets:
        settings = dataset_config.get(accession, {})
        preferred = int(settings.get("preferred_total_subjects", 4))
        maximum = int(settings.get("max_total_subjects", 8))
        total = min(preferred, maximum)
        balance_by = str(settings.get("balance_by_column", "group_original"))
        candidates = _selection_frame(accession)
        selected = _balanced_subjects(candidates, balance_by, total)

        for _, row in selected.iterrows():
            subject_id = str(row.get("subject_id", ""))
            group = row.get("group_original", pd.NA)
            stratum = "missing" if pd.isna(group) else str(group)
            balanced = balance_by in candidates and candidates[balance_by].nunique(dropna=True) > 1
            rows.append(
                {
                    "dataset": accession,
                    "subject_id": subject_id,
                    "group_original": group,
                    "selection_stratum": stratum,
                    "selected": True,
                    "selection_reason": (
                        f"Balanced by {balance_by}; selected for metadata/event/channel "
                        "pilot coverage."
                        if balanced
                        else "Selected for metadata/event/channel pilot coverage."
                    ),
                    "metadata_available": bool(row.get("metadata_available", False)),
                    "events_available": bool(row.get("events_available", False)),
                    "channels_available": bool(row.get("channels_available", False)),
                    "raw_download_status": "not_attempted",
                    "notes": "Group label used only for balancing; no clinical interpretation.",
                }
            )

    return pd.DataFrame(
        rows,
        columns=[
            "dataset",
            "subject_id",
            "group_original",
            "selection_stratum",
            "selected",
            "selection_reason",
            "metadata_available",
            "events_available",
            "channels_available",
            "raw_download_status",
            "notes",
        ],
    )


def write_pilot_subjects(frame: pd.DataFrame, output_path: str | Path) -> Path:
    """Write the pilot-subject table."""

    path = resolve_project_path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)
    return path
