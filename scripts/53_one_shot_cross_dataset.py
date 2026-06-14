"""Decide whether one-shot cross-dataset convergence is defensible."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import resolve_project_path  # noqa: E402
from postcovid_eeg.one_shot_reporting import markdown_table, write_csv, write_markdown  # noqa: E402


def main() -> int:
    decision = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007605_rescue_decision.csv"))
    ready = bool(decision.loc[decision["criterion"].eq("full_ds007605_analysis_ready"), "passed"].iloc[0])
    status = pd.DataFrame(
        [
            {"component": "ds007823", "status": "included_primary", "notes": "Final reduced model and manuscript synthesis completed."},
            {"component": "ds007605", "status": "deferred" if not ready else "candidate", "notes": "PVT-context rescue does not establish direct comparability in this run."},
            {"component": "cross_dataset_convergence", "status": "deferred" if not ready else "not_run_pending_manual_review", "notes": "No raw pooling; convergence requires defensible comparable within-dataset effects."},
        ]
    )
    write_csv(status, resolve_project_path("results/tables/one_shot_cross_dataset_status.csv"))
    write_markdown(
        resolve_project_path("docs/one_shot_cross_dataset_deferred_report.md"),
        "One-Shot Cross-Dataset Deferred Report",
        [
            "## Outcome",
            "Cross-dataset convergence is deferred.",
            "## Rationale",
            markdown_table(status),
            "The ds007823 primary inference uses resting eyes-closed/eyes-open conditions, whereas ds007605 currently remains a PVT-context feasibility dataset with unresolved full-analysis preprocessing and semantic comparability requirements.",
        ],
    )
    print("One-shot cross-dataset decision complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
