"""ds007823 expanded-pilot selection for Phase 3A."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.config import resolve_project_path
from postcovid_eeg.openneuro_access import is_raw_eeg_path

DATASET = "ds007823"


def _read_csv(path: str | Path, **kwargs: Any) -> pd.DataFrame:
    target = resolve_project_path(path)
    if not target.exists():
        return pd.DataFrame()
    return pd.read_csv(target, **kwargs)


def _subject_has_metadata(subject_id: str, table_name: str) -> bool:
    frame = _read_csv(f"results/tables/{DATASET}_{table_name}.csv")
    if frame.empty or "relative_path" not in frame:
        return False
    token = f"{subject_id}/"
    return frame["relative_path"].astype(str).str.contains(token, regex=False).any()


def _raw_available(subject_id: str, root: str | Path = "data/raw_pilot/ds007823") -> bool:
    raw_root = resolve_project_path(root)
    subject_root = raw_root / subject_id
    if not subject_root.exists():
        return False
    return any(path.is_file() and is_raw_eeg_path(path.name) for path in subject_root.rglob("*"))


def _phase2_subjects() -> set[str]:
    frame = _read_csv("results/tables/phase2_pilot_subjects.csv")
    if frame.empty:
        return set()
    return set(
        frame.loc[frame["dataset"].astype(str) == DATASET, "subject_id"].dropna().astype(str)
    )


def _round_robin_by_stratum(frame: pd.DataFrame, n: int) -> pd.DataFrame:
    strata = []
    for _, group in frame.groupby("selection_stratum", sort=True):
        strata.append(
            group.sort_values(
                ["phase2_pilot_subject", "selection_score", "subject_id"],
                ascending=[False, False, True],
                kind="stable",
            )
        )
    chosen: list[Any] = []
    idx = 0
    while len(chosen) < n:
        added = False
        for stratum in strata:
            if idx < len(stratum) and len(chosen) < n:
                chosen.append(stratum.index[idx])
                added = True
        if not added:
            break
        idx += 1
    return frame.loc[chosen]


def select_ds007823_expanded_pilot(
    *,
    n: int,
    config: dict[str, Any],
) -> pd.DataFrame:
    """Select an expanded ds007823 pilot while preserving Phase 2 subjects."""

    maximum = int(config["selection"].get("maximum_total_subjects", 48))
    requested = min(int(n), maximum)
    excluded = set(config["selection"].get("exclude_subjects", []))
    harmonized = _read_csv(f"results/tables/{DATASET}_harmonized_metadata_preliminary.csv")
    if harmonized.empty:
        raise RuntimeError("ds007823 harmonized metadata is missing.")
    for column in ["subject_id", "group_original", "sex"]:
        if column not in harmonized:
            harmonized[column] = pd.NA
    phase2 = _phase2_subjects()
    frame = harmonized.loc[~harmonized["subject_id"].isin(excluded)].copy()
    frame["dataset"] = DATASET
    frame["phase2_pilot_subject"] = frame["subject_id"].astype(str).isin(phase2)
    frame["metadata_available"] = frame["subject_id"].notna()
    frame["events_available"] = [
        _subject_has_metadata(str(subject), "events_summary") for subject in frame["subject_id"]
    ]
    frame["channels_available"] = [
        _subject_has_metadata(str(subject), "channels_summary") for subject in frame["subject_id"]
    ]
    frame["raw_already_available"] = [
        _raw_available(str(subject)) for subject in frame["subject_id"]
    ]
    frame["selection_stratum"] = (
        frame["group_original"].fillna("missing").astype(str)
        + "|"
        + frame["sex"].fillna("missing").astype(str)
    )
    frame["selection_score"] = (
        frame["metadata_available"].astype(int)
        + frame["events_available"].astype(int)
        + frame["channels_available"].astype(int)
        + frame["raw_already_available"].astype(int)
        + frame["phase2_pilot_subject"].astype(int)
    )
    selected = _round_robin_by_stratum(frame, requested).copy()
    selected["selected"] = True
    selected["selection_reason"] = (
        "Expanded pilot balance by group_original and sex; group labels are sampling strata only."
    )
    selected["raw_download_status"] = selected["raw_already_available"].map(
        {True: "already_available", False: "planned"}
    )
    selected["notes"] = "No clinical meaning is assigned to group_original in Phase 3A."
    columns = [
        "dataset",
        "subject_id",
        "group_original",
        "sex",
        "selection_stratum",
        "selected",
        "selection_reason",
        "phase2_pilot_subject",
        "metadata_available",
        "events_available",
        "channels_available",
        "raw_already_available",
        "raw_download_status",
        "notes",
    ]
    return selected[columns].sort_values(["selection_stratum", "subject_id"], kind="stable")


def audit_selection_balance(selection: pd.DataFrame) -> pd.DataFrame:
    """Summarize expanded-pilot sampling balance without interpretation."""

    rows = []
    for columns in [["group_original"], ["sex"], ["group_original", "sex"]]:
        if not set(columns) <= set(selection.columns):
            continue
        counts = selection.groupby(columns, dropna=False).size().reset_index(name="n_selected")
        counts.insert(0, "audit_dimension", "+".join(columns))
        rows.append(counts)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def write_phase3a_selection_outputs(
    selection: pd.DataFrame,
    config: dict[str, Any],
) -> Path:
    """Write selection table and a concise report."""

    output = resolve_project_path(config["outputs"]["selected_subjects"])
    output.parent.mkdir(parents=True, exist_ok=True)
    selection.to_csv(output, index=False)
    balance = audit_selection_balance(selection)
    balance_path = resolve_project_path("results/tables/phase3a_ds007823_selection_balance.csv")
    balance.to_csv(balance_path, index=False)
    report = resolve_project_path("results/reports/phase3a_ds007823_selection_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Phase 3A ds007823 Selection Report",
        "",
        f"- Selected subjects: {len(selection)}",
        f"- Phase 2 subjects included: {int(selection['phase2_pilot_subject'].sum())}",
        "- `group_original` was used only for sampling balance and QC attrition audit.",
        "",
        "## Balance",
        "",
        _markdown_table(balance) if not balance.empty else "_No balance rows._",
    ]
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output


def _markdown_table(frame: pd.DataFrame) -> str:
    headers = [str(column) for column in frame.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in frame.fillna("").iterrows():
        lines.append("| " + " | ".join(str(row[column]) for column in frame.columns) + " |")
    return "\n".join(lines)
