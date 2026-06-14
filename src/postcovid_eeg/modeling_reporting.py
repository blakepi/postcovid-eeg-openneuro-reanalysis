"""Markdown report helpers for Phase 4B modeling-unlock review."""

# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path

import pandas as pd

NO_INFERENCE_SENTENCE = "No inference was run, and no p-values, group effect sizes, classifiers, or scientific EEG claims were produced."


def markdown_table(frame: pd.DataFrame, max_rows: int = 30) -> str:
    if frame.empty:
        return "_No rows._"
    shown = frame.head(max_rows).fillna("")
    headers = [str(column) for column in shown.columns]
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in shown.iterrows():
        lines.append("| " + " | ".join(str(row[column]) for column in shown.columns) + " |")
    return "\n".join(lines)


def write_report(path: str | Path, title: str, sections: list[str]) -> Path:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join([f"# {title}", "", NO_INFERENCE_SENTENCE, "", *sections]) + "\n", encoding="utf-8")
    return output


def human_approval_checklist() -> str:
    return "\n".join(
        [
            "- [ ] Approve eyes-closed as primary condition.",
            "- [ ] Decide whether eyes-open is secondary, exploratory, or QC-only.",
            "- [ ] Confirm recovery remains excluded.",
            "- [ ] Approve primary feature families.",
            "- [ ] Approve exclusion of aperiodic proxy outputs.",
            "- [ ] Decide whether to run Phase 4C true specparam extraction before Phase 5.",
            "- [ ] Approve model tiers.",
            "- [ ] Approve covariates.",
            "- [ ] Approve multiple-testing correction scope.",
            "- [ ] Approve excluded-row policy.",
            "- [ ] Explicitly authorize Phase 5 inference by editing modeling lock.",
        ]
    )
