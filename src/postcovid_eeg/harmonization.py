"""Metadata harmonization skeletons with explicit missing-field audit."""

from __future__ import annotations

import re
from collections.abc import Mapping

import pandas as pd

STANDARD_COLUMNS = [
    "dataset",
    "subject_id",
    "age",
    "sex",
    "group_original",
    "group_harmonized",
    "covid_status",
    "post_covid_status",
    "cognitive_symptom_group",
    "fatigue_score",
    "facit_fatigue",
    "hads_anxiety",
    "hads_depression",
    "psqi",
    "pvt_available",
    "pvt_behavior_available",
    "resting_state_available",
    "eyes_closed_available",
    "eyes_open_available",
    "notes",
]

CANDIDATE_PATTERNS = {
    "subject_id": [r"^participant_id$", r"^subject_id$", r"^subj"],
    "age": [r"^age$", r"age_year", r"years_of_age", r"birth"],
    "sex": [r"^sex$", r"gender", r"biological_sex"],
    "group_original": [
        r"group",
        r"status",
        r"covid",
        r"sars",
        r"patient",
        r"control",
        r"healthy",
        r"contact",
        r"case",
        r"diagnosis",
        r"condition",
    ],
    "covid_status": [r"group", r"status", r"covid", r"sars", r"patient", r"control"],
    "post_covid_status": [
        r"post.*covid",
        r"post_covid",
        r"postcovid",
        r"long.*covid",
        r"pcs",
        r"pcc",
    ],
    "cognitive_symptom_group": [
        r"cognitive",
        r"cognition",
        r"brain_fog",
        r"fog",
        r"symptom",
        r"complaint",
        r"pcs",
        r"pcc",
        r"postcovid",
        r"post_covid",
    ],
    "fatigue_score": [r"fatigue", r"facit", r"tired", r"exhaust"],
    "facit_fatigue": [r"facit"],
    "hads_anxiety": [r"hads.*anx", r"hads_a", r"anxiety", r"anx"],
    "hads_depression": [r"hads.*dep", r"hads_d", r"depression", r"depress"],
    "psqi": [r"psqi", r"sleep"],
    "pvt_available": [
        r"pvt",
        r"reaction",
        r"(^|_)rt($|_)",
        r"lapse",
        r"vigilance",
        r"psychomotor",
    ],
    "pvt_behavior_available": [
        r"pvt",
        r"reaction",
        r"(^|_)rt($|_)",
        r"lapse",
        r"vigilance",
        r"psychomotor",
    ],
}


def standardize_subject_id(value: str) -> str:
    """Return a conservative BIDS-like subject identifier."""

    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "na", "n/a"}:
        return ""
    text = text.replace(" ", "")
    if text.lower().startswith("sub-"):
        return "sub-" + text[4:]
    return "sub-" + text


def infer_candidate_columns(df: pd.DataFrame) -> dict[str, list[str]]:
    """Infer plausible source columns without selecting or recoding values."""

    result: dict[str, list[str]] = {}
    for canonical, patterns in CANDIDATE_PATTERNS.items():
        matches = []
        for column in df.columns:
            lower = column.lower()
            if any(re.search(pattern, lower) for pattern in patterns):
                matches.append(column)
        result[canonical] = matches
    return result


def _merge_phenotypes(
    participants: pd.DataFrame, phenotype_tables: Mapping[str, pd.DataFrame]
) -> pd.DataFrame:
    merged = participants.copy()
    for name, table in phenotype_tables.items():
        if "participant_id" not in table.columns:
            continue
        renamed = table.copy()
        duplicate_columns = [
            column
            for column in renamed.columns
            if column in merged.columns and column != "participant_id"
        ]
        renamed = renamed.rename(
            columns={column: f"{column}__{name}" for column in duplicate_columns}
        )
        merged = merged.merge(renamed, on="participant_id", how="left")
    return merged


def _first_column(df: pd.DataFrame, candidates: list[str]) -> tuple[str | None, pd.Series]:
    for column in candidates:
        if column in df.columns:
            return column, df[column]
    return None, pd.Series([pd.NA] * len(df), index=df.index, dtype="object")


def harmonize_metadata(
    accession: str,
    participants: pd.DataFrame,
    phenotype_tables: dict[str, pd.DataFrame],
) -> pd.DataFrame:
    """Create preliminary harmonized metadata without inventing labels."""

    if participants.empty:
        return pd.DataFrame(columns=STANDARD_COLUMNS)
    if "participant_id" not in participants.columns:
        raise ValueError("participants table must include participant_id for harmonization.")

    merged = _merge_phenotypes(participants, phenotype_tables)
    candidates = infer_candidate_columns(merged)
    output = pd.DataFrame(
        {
            "dataset": accession,
            "subject_id": merged["participant_id"].map(standardize_subject_id),
        }
    )
    source_notes = []
    for canonical in STANDARD_COLUMNS:
        if canonical in {"dataset", "subject_id", "notes"}:
            continue
        source_column, values = _first_column(merged, candidates.get(canonical, []))
        output[canonical] = values
        output[f"source_{canonical}_column"] = source_column
        source_notes.append(f"{canonical}:{source_column or 'missing'}")

    output["group_harmonized"] = pd.NA
    output["notes"] = "source_columns=" + ";".join(source_notes)
    return output


def validate_harmonized_metadata(df: pd.DataFrame) -> pd.DataFrame:
    """Return an audit table for standard harmonized columns."""

    rows = []
    for column in STANDARD_COLUMNS:
        present = column in df.columns
        rows.append(
            {
                "column": column,
                "present": present,
                "n_missing": int(df[column].isna().sum()) if present else None,
                "severity": "required"
                if column in {"dataset", "subject_id"}
                else "planned_optional",
            }
        )
    return pd.DataFrame(rows)


def first_present_column(
    frame: pd.DataFrame, candidates: list[str] | tuple[str, ...]
) -> str | None:
    """Return the first candidate column present in a table."""

    for candidate in candidates:
        if candidate in frame.columns:
            return candidate
    return None


def harmonize_metadata_tables(
    tables: Mapping[str, pd.DataFrame],
    column_map: Mapping[str, Mapping[str, list[str]]],
    canonical_columns: list[str],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compatibility harmonizer used by the initial scaffold tests."""

    harmonized_rows: list[pd.DataFrame] = []
    audit_rows: list[dict[str, str | bool | None]] = []

    for accession, frame in tables.items():
        if "participant_id" not in frame.columns:
            raise ValueError(f"{accession} participants must include participant_id")
        dataset_map = column_map.get(accession, {})
        output = pd.DataFrame({"dataset": accession, "participant_id": frame["participant_id"]})

        for canonical in canonical_columns:
            if canonical in {"dataset", "participant_id"}:
                continue
            candidates = dataset_map.get(canonical, [])
            selected = first_present_column(frame, candidates)
            output[canonical] = frame[selected] if selected is not None else pd.NA
            audit_rows.append(
                {
                    "dataset": accession,
                    "canonical_column": canonical,
                    "candidate_columns": ",".join(candidates),
                    "selected_column": selected,
                    "present": selected is not None,
                }
            )
        harmonized_rows.append(output)

    if not harmonized_rows:
        raise ValueError("No metadata tables were supplied for harmonization.")
    return pd.concat(harmonized_rows, ignore_index=True), pd.DataFrame(audit_rows)
