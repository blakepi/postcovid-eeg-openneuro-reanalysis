"""Markdown reporting helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.utils import ensure_parent


def render_status_badge(status: str) -> str:
    """Render a plain-text status badge for Markdown reports."""

    normalized = status.strip().lower().replace(" ", "_")
    labels = {
        "complete": "[complete]",
        "ok": "[ok]",
        "warning": "[warning]",
        "missing": "[missing]",
        "not_run": "[not run]",
        "blocked": "[blocked]",
    }
    return labels.get(normalized, f"[{normalized}]")


def _markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows._\n"
    frame = df.fillna("")
    headers = [str(column) for column in frame.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in frame.iterrows():
        values = [str(row[column]).replace("\n", " ") for column in frame.columns]
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines) + "\n"


def write_markdown_table(
    df: pd.DataFrame,
    path: Path,
    title: str | None = None,
    append: bool = False,
) -> None:
    """Write or append a Markdown table."""

    output = ensure_parent(path)
    mode = "a" if append else "w"
    with output.open(mode, encoding="utf-8") as handle:
        if title:
            handle.write(f"\n## {title}\n\n")
        handle.write(_markdown_table(df))
        handle.write("\n")


def write_phase0_summary_report(output_path: Path, inputs: dict) -> None:
    """Write the Phase 0 completion report."""

    provenance = inputs.get("provenance", {})
    checks = inputs.get("checks", [])
    warnings = inputs.get("warnings", [])
    lines = [
        "# Phase 0 Completion Report",
        "",
        "## Scope",
        "",
        (
            "This report summarizes Phase 0 infrastructure only. It contains no raw EEG "
            "results, group comparisons, or scientific claims."
        ),
        "",
        "## Provenance",
        "",
        f"- Generated at UTC: {provenance.get('timestamp_utc', 'not available')}",
        f"- Git commit: {provenance.get('git_commit') or 'unavailable'}",
        f"- Python version: {provenance.get('python_version', 'not available')}",
        "",
        "## Completion Checks",
        "",
    ]
    for check in checks:
        lines.append(f"- {render_status_badge(check['status'])} {check['item']}")
    lines.extend(["", "## Known Warnings", ""])
    if warnings:
        lines.extend(f"- {warning}" for warning in warnings)
    else:
        lines.append("- No warnings recorded by the report generator.")
    lines.extend(
        [
            "",
        "## Phase 1 Readiness",
        "",
        (
            "Phase 1 can begin after metadata download/access is confirmed and local "
            "inventory outputs are generated for both datasets. Raw EEG preprocessing "
            "remains out of scope until metadata, task, channel, event, and covariate "
            "audits are reviewed."
        ),
            "",
        "## Phase Boundary",
        "",
        (
            "No raw EEG preprocessing, subject-level feature extraction, group comparison, "
            "or final scientific conclusion was generated in Phase 0."
        ),
            "",
        ]
    )
    ensure_parent(output_path).write_text("\n".join(lines), encoding="utf-8")


def render_phase0_report(
    *,
    provenance: dict[str, Any],
    configs_loaded: list[str],
    notes: list[str] | None = None,
) -> str:
    """Compatibility renderer for the initial scaffold tests."""

    notes = notes or []
    lines = [
        "# Generated Phase 0 Status Report",
        "",
        "This generated report is limited to Phase 0 infrastructure status.",
        "It does not contain raw EEG results, group comparisons, or scientific conclusions.",
        "",
        (
            "- Generated at UTC: "
            f"{provenance.get('timestamp_utc') or provenance.get('generated_at_utc')}"
        ),
        f"- Git commit: {provenance.get('git_commit') or 'unavailable'}",
        (
            "- Python version: "
            f"{provenance.get('python_version') or provenance.get('python', {}).get('version')}"
        ),
        "",
        "## Configs Loaded",
        "",
    ]
    lines.extend(f"- {name}" for name in configs_loaded)
    if notes:
        lines.extend(["", "## Notes", ""])
        lines.extend(f"- {note}" for note in notes)
    lines.append("")
    return "\n".join(lines)
