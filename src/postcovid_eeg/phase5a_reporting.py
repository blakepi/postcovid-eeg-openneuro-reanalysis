"""Phase 5A report generation helpers."""

# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path

import pandas as pd

PHASE5A_CAVEAT = "Phase 5A outputs are statistical group-association estimates for pre-approved ds007823 features. They are not causal, diagnostic, biomarker, or manuscript-level mechanistic claims. Human interpretation is required before manuscript drafting."
BLOCKED_SENTENCE = "Phase 5A inference was blocked because the modeling lock was not human-approved. No inference was run."


def markdown_table(frame: pd.DataFrame, max_rows: int = 30) -> str:
    """Render a small markdown table."""

    if frame is None or frame.empty:
        return "_No rows._"
    shown = frame.head(max_rows).fillna("").copy()
    headers = [str(column) for column in shown.columns]
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in shown.iterrows():
        values = [str(row[column]).replace("|", "/") for column in shown.columns]
        lines.append("| " + " | ".join(values) + " |")
    if len(frame) > max_rows:
        lines.append(f"\n_Showing {max_rows} of {len(frame)} rows._")
    return "\n".join(lines)


def write_markdown(path: str | Path, title: str, sections: list[str]) -> Path:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join([f"# {title}", "", PHASE5A_CAVEAT, "", *sections]) + "\n", encoding="utf-8")
    return output


def generate_phase5a_completion_report(path: str | Path, sections: list[str]) -> Path:
    return write_markdown(path, "Phase 5A ds007823 Post-Approval Completion Report", sections)


def generate_phase5a_human_stats_review_packet(path: str | Path, sections: list[str]) -> Path:
    return write_markdown(path, "Phase 5A ds007823 Results Review Packet", sections)


def generate_blocked_report(path: str | Path, validation: pd.DataFrame, message: str) -> Path:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "# Phase 5A ds007823 Blocked Report\n\n"
        + BLOCKED_SENTENCE
        + "\n\n"
        + f"Blocking reason: {message}\n\n"
        + markdown_table(validation)
        + "\n",
        encoding="utf-8",
    )
    return output
