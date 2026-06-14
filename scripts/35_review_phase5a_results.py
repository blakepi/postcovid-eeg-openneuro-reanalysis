"""Review Phase 5A results and diagnostics for Phase 5B."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.model_diagnostics_review import flag_diagnostic_issues, summarize_diagnostic_flags  # noqa: E402
from postcovid_eeg.phase5b_review import load_phase5a_outputs, summarize_by_condition, summarize_by_feature_family, summarize_nominal_and_fdr, summarize_phase5a_results  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5b_statistical_review.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    outputs = load_phase5a_outputs(config)
    results = outputs["results"]
    flagged = flag_diagnostic_issues(outputs["diagnostics"], config)
    join_cols = ["condition", "feature_family", "feature_name", "region", "model_tier"]
    diagnostic_cols = [col for col in flagged.columns if col.startswith("flag_") or col in [*join_cols, "diagnostic_flag_count", "diagnostic_status", "condition_number", "max_abs_standardized_residual", "max_cooks_distance"]]
    review = results.merge(flagged[diagnostic_cols], on=join_cols, how="left")
    review["phase5b_review_note"] = "Nominal p-values are review flags only; FDR status and diagnostics govern readiness."
    diagnostic_summary = summarize_diagnostic_flags(flagged)
    top = summarize_phase5a_results(results)
    by_condition = summarize_by_condition(results)
    nominal = summarize_nominal_and_fdr(results)
    family = summarize_by_feature_family(results)
    family["summary_level"] = "condition_feature_family_model_tier"
    model_family_summary = family
    for frame, path in [
        (diagnostic_summary, config["outputs"]["diagnostic_summary"]),
        (review, config["outputs"]["result_review_table"]),
        (model_family_summary, config["outputs"]["model_family_summary"]),
    ]:
        output = resolve_project_path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(output, index=False)
    extra = resolve_project_path("results/tables/phase5b_ds007823_result_counts_summary.csv")
    extra.parent.mkdir(parents=True, exist_ok=True)
    top.assign(summary_level="top").to_csv(extra, index=False)
    by_condition.to_csv(resolve_project_path("results/tables/phase5b_ds007823_condition_summary.csv"), index=False)
    nominal.to_csv(resolve_project_path("results/tables/phase5b_ds007823_nominal_fdr_summary.csv"), index=False)
    provenance = make_provenance_record("scripts/35_review_phase5a_results.py", [CONFIG_PATH, config["inputs"]["phase5a_results"], config["inputs"]["phase5a_diagnostics"]], {"review_rows": len(review), "diagnostic_summary_rows": len(diagnostic_summary)})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5b_results_review_provenance.json"))
    print(f"Phase 5B results review complete: review_rows={len(review)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
