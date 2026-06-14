"""One-shot reporting helpers."""

# ruff: noqa: E501

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pandas as pd


def ensure_parent(path: str | Path) -> Path:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    return output


def markdown_table(frame: pd.DataFrame, max_rows: int = 40) -> str:
    if frame is None or frame.empty:
        return "_No rows._"
    shown = frame.head(max_rows).fillna("")
    lines = ["| " + " | ".join(map(str, shown.columns)) + " |", "| " + " | ".join(["---"] * len(shown.columns)) + " |"]
    for _, row in shown.iterrows():
        lines.append("| " + " | ".join(str(row[col]).replace("|", "/") for col in shown.columns) + " |")
    if len(frame) > max_rows:
        lines.append(f"\n_Showing {max_rows} of {len(frame)} rows._")
    return "\n".join(lines)


def write_markdown(path: str | Path, title: str, sections: Iterable[str]) -> Path:
    output = ensure_parent(path)
    output.write_text("\n".join([f"# {title}", "", *sections]) + "\n", encoding="utf-8")
    return output


def write_csv(frame: pd.DataFrame, path: str | Path) -> Path:
    output = ensure_parent(path)
    frame.to_csv(output, index=False)
    return output


def safe_read_csv(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path) if Path(path).exists() else pd.DataFrame()


def write_manifest(paths: list[str | Path], output_path: str | Path) -> pd.DataFrame:
    rows = []
    for path in paths:
        target = Path(path)
        rows.append({"path": str(target).replace("\\", "/"), "exists": target.exists(), "size_bytes": target.stat().st_size if target.exists() else 0})
    manifest = pd.DataFrame(rows)
    write_csv(manifest, output_path)
    return manifest
