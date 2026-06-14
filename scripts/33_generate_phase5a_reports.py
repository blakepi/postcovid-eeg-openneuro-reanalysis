"""Generate Phase 5A reports after approved modeling."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.phase5a_diagnostics import check_model_assumptions_summary  # noqa: E402
from postcovid_eeg.phase5a_reporting import generate_phase5a_completion_report, generate_phase5a_human_stats_review_packet, markdown_table  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5a_inference.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    results = pd.read_csv(resolve_project_path(config["outputs"]["corrected_results"]))
    diagnostics = pd.read_csv(resolve_project_path(config["outputs"]["diagnostics"]))
    audit = pd.read_csv(resolve_project_path(config["outputs"]["model_input_audit"]))
    summary = check_model_assumptions_summary(diagnostics)
    sections = ["## Model input audit", markdown_table(audit), "## Corrected results", markdown_table(results, 60), "## Diagnostics", markdown_table(summary)]
    generate_phase5a_completion_report(resolve_project_path(config["outputs"]["completion_report"]), sections)
    generate_phase5a_human_stats_review_packet(resolve_project_path(config["outputs"]["human_stats_review_packet"]), sections + ["## Human review questions", "Are assumptions acceptable? Should Phase 5B add robust/permutation sensitivity? Should eyes-open remain deferred?"])
    rec = resolve_project_path("docs/phase_5b_ds007823_stats_review_recommendation.md")
    rec.parent.mkdir(parents=True, exist_ok=True)
    rec.write_text("# Phase 5B ds007823 Stats Review Recommendation\n\nHuman statistical review is required before interpretation or manuscript use.\n", encoding="utf-8")
    report = resolve_project_path("results/reports/phase5a_ds007823_modeling_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("# Phase 5A ds007823 Modeling Report\n\n" + markdown_table(results, 60) + "\n", encoding="utf-8")
    resolve_project_path("results/figures/phase5a").mkdir(parents=True, exist_ok=True)
    provenance = make_provenance_record("scripts/33_generate_phase5a_reports.py", [CONFIG_PATH], {"results_rows": len(results)})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5a_report_provenance.json"))
    print("Phase 5A reports generated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
