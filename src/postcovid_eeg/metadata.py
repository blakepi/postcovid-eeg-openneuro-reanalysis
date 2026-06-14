"""Metadata-loading and audit utilities."""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path

import pandas as pd


class MetadataError(RuntimeError):
    """Raised when metadata cannot support a requested operation."""


def load_participants_tsv(dataset_root: Path) -> pd.DataFrame:
    """Load participants.tsv when present, otherwise return an empty table."""

    path = dataset_root / "participants.tsv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, sep="\t", dtype="string")


def load_participants_json(dataset_root: Path) -> dict:
    """Load participants.json when present, otherwise return an empty mapping."""

    path = dataset_root / "participants.json"
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def find_phenotype_files(dataset_root: Path) -> list[Path]:
    """Find phenotype TSV files."""

    phenotype_dir = dataset_root / "phenotype"
    if not phenotype_dir.exists():
        return []
    return sorted(phenotype_dir.rglob("*.tsv"))


def load_phenotype_tables(dataset_root: Path) -> dict[str, pd.DataFrame]:
    """Load all phenotype TSV files under phenotype/."""

    tables: dict[str, pd.DataFrame] = {}
    for path in find_phenotype_files(dataset_root):
        tables[path.relative_to(dataset_root).as_posix()] = pd.read_csv(
            path, sep="\t", dtype="string"
        )
    return tables


def summarize_missingness(df: pd.DataFrame) -> pd.DataFrame:
    """Return a column-level missingness summary."""

    rows = []
    total = len(df)
    for column in df.columns:
        missing = int(df[column].isna().sum())
        rows.append(
            {
                "column": column,
                "dtype": str(df[column].dtype),
                "n_rows": total,
                "n_missing": missing,
                "pct_missing": 0.0 if total == 0 else round(100 * missing / total, 3),
                "n_unique_nonmissing": int(df[column].dropna().nunique()),
            }
        )
    return pd.DataFrame(
        rows,
        columns=["column", "dtype", "n_rows", "n_missing", "pct_missing", "n_unique_nonmissing"],
    )


def summarize_categorical_values(df: pd.DataFrame, max_unique: int = 30) -> pd.DataFrame:
    """Summarize low-cardinality categorical-like columns."""

    rows = []
    for column in df.columns:
        values = df[column].dropna()
        unique_values = sorted(str(value) for value in values.unique())
        if len(unique_values) <= max_unique:
            rows.append(
                {
                    "column": column,
                    "n_unique": len(unique_values),
                    "values": "; ".join(unique_values),
                }
            )
    return pd.DataFrame(rows, columns=["column", "n_unique", "values"])


def basic_range_checks(df: pd.DataFrame) -> pd.DataFrame:
    """Run conservative range checks for obvious impossible values."""

    rows = []
    for column in df.columns:
        lower = column.lower()
        numeric = pd.to_numeric(df[column], errors="coerce")
        if numeric.notna().sum() == 0:
            continue
        rule = None
        invalid = pd.Series(False, index=df.index)
        if "age" in lower:
            rule = "0 <= age <= 120"
            invalid = (numeric < 0) | (numeric > 120)
        elif any(token in lower for token in ["score", "fatigue", "hads", "psqi"]):
            rule = "score >= 0"
            invalid = numeric < 0
        if rule:
            rows.append(
                {
                    "column": column,
                    "rule": rule,
                    "n_checked": int(numeric.notna().sum()),
                    "n_invalid": int(invalid.sum()),
                    "min": float(numeric.min()),
                    "max": float(numeric.max()),
                }
            )
    return pd.DataFrame(rows, columns=["column", "rule", "n_checked", "n_invalid", "min", "max"])


def validate_columns(
    frame: pd.DataFrame,
    required: Iterable[str],
    *,
    context: str,
    strict: bool = True,
) -> pd.DataFrame:
    """Verify required columns and optionally raise a clear error."""

    rows = []
    missing = []
    for column in required:
        present = column in frame.columns
        rows.append({"context": context, "column": column, "present": present})
        if not present:
            missing.append(column)
    if strict and missing:
        raise MetadataError(f"Missing required columns in {context}: {', '.join(missing)}")
    return pd.DataFrame(rows)


def load_participants(path: str | Path, *, strict: bool = True) -> pd.DataFrame:
    """Compatibility helper for loading a participants.tsv path."""

    source = Path(path)
    if not source.exists():
        if strict:
            raise FileNotFoundError(f"Required TSV file does not exist: {source}")
        return pd.DataFrame()
    frame = pd.read_csv(source, sep="\t", dtype="string")
    validate_columns(frame, ("participant_id",), context=str(source), strict=strict)
    return frame


def missingness_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Compatibility alias."""

    return summarize_missingness(frame)
