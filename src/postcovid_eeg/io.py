"""Small I/O wrappers used by Phase 0 scripts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.utils import ensure_parent


def read_tsv(path: str | Path) -> pd.DataFrame:
    """Read a TSV file and fail clearly if it is missing."""

    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"Required TSV file does not exist: {source}")
    return pd.read_csv(source, sep="\t", dtype="string")


def write_table(frame: pd.DataFrame, path: str | Path) -> Path:
    """Write a table as TSV or CSV based on suffix."""

    output = ensure_parent(path)
    suffix = output.suffix.lower()
    if suffix == ".csv":
        frame.to_csv(output, index=False)
    else:
        frame.to_csv(output, sep="\t", index=False)
    return output


def write_json(data: dict[str, Any] | list[Any], path: str | Path) -> Path:
    """Write a JSON artifact with stable indentation."""

    output = ensure_parent(path)
    with output.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return output
