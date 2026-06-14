"""Phase 5B reporting helpers."""

# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path

import pandas as pd

PHASE5B_CAVEAT = "Phase 5B is a statistical review and robustness audit. It does not make biomarker, diagnostic, causal, cross-dataset, recovery, classifier, or manuscript-level mechanistic claims."


def markdown_table(frame: pd.DataFrame, max_rows: int = 40) -> str:
    """Render a dataframe as a compact markdown table."""

    if frame is None or frame.empty:
        return "_No rows._"
    shown = frame.head(max_rows).fillna("")
    lines = ["| " + " | ".join(map(str, shown.columns)) + " |", "| " + " | ".join(["---"] * len(shown.columns)) + " |"]
    for _, row in shown.iterrows():
        lines.append("| " + " | ".join(str(row[col]).replace("|", "/") for col in shown.columns) + " |")
    if len(frame) > max_rows:
        lines.append(f"\n_Showing {max_rows} of {len(frame)} rows._")
    return "\n".join(lines)


def write_phase5b_report(path: str | Path, title: str, sections: list[str]) -> Path:
    """Write a Phase 5B markdown report."""

    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join([f"# {title}", "", PHASE5B_CAVEAT, "", *sections]) + "\n", encoding="utf-8")
    return output
