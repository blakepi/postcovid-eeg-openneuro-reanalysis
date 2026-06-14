"""Run bounded ds007605 rescue audit."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import resolve_project_path  # noqa: E402
from postcovid_eeg.one_shot_ds007605 import amplitude_and_retention_audit, decide_ds007605_outcome, rescue_input_audit  # noqa: E402
from postcovid_eeg.one_shot_reporting import markdown_table, write_csv, write_markdown  # noqa: E402


def main() -> int:
    input_audit = rescue_input_audit()
    raw = pd.read_csv(resolve_project_path("results/tables/phase2_raw_reading_audit.csv"))
    metadata = pd.read_csv(resolve_project_path("results/tables/ds007605_harmonized_metadata_preliminary.csv"))
    amplitude, retention = amplitude_and_retention_audit(raw)
    decision = decide_ds007605_outcome(input_audit, amplitude, retention, metadata)
    write_csv(input_audit, resolve_project_path("results/tables/one_shot_ds007605_rescue_input_audit.csv"))
    write_csv(amplitude, resolve_project_path("results/tables/one_shot_ds007605_amplitude_unit_audit.csv"))
    write_csv(retention, resolve_project_path("results/tables/one_shot_ds007605_epoch_retention_diagnostic.csv"))
    write_csv(decision, resolve_project_path("results/tables/one_shot_ds007605_rescue_decision.csv"))
    write_markdown(
        resolve_project_path("docs/one_shot_ds007605_rescue_plan.md"),
        "One-Shot ds007605 Rescue Plan",
        [
            "## Scope",
            "The ds007605 rescue is bounded to pilot feasibility, amplitude-unit sanity, epoch-retention diagnostics, and semantic comparability review. It does not run full ds007605 inference unless all success criteria are met.",
            "## Input audit",
            markdown_table(input_audit),
            "## Decision criteria",
            markdown_table(decision),
        ],
    )
    if not bool(decision.loc[decision["criterion"].eq("full_ds007605_analysis_ready"), "passed"].iloc[0]):
        write_markdown(
            resolve_project_path("docs/one_shot_ds007605_deferred_report.md"),
            "One-Shot ds007605 Deferred Report",
            [
                "## Outcome",
                "ds007605 is deferred from inferential and cross-dataset analysis in this one-shot run.",
                "## Rationale",
                markdown_table(decision),
                "The available evidence supports treating ds007605 as a PVT-context feasibility dataset requiring separate preprocessing and semantic review, not as a directly comparable resting eyes-closed validation dataset for ds007823.",
            ],
        )
    print("One-shot ds007605 rescue audit complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
