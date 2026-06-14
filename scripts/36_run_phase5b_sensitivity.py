"""Run Phase 5B sensitivity checks."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.phase5b_review import load_phase5a_outputs  # noqa: E402
from postcovid_eeg.phase5b_sensitivity import run_phase5b_sensitivity  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5b_statistical_review.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    phase5a_config = load_yaml(resolve_project_path(config["inputs"]["phase5a_config"]))
    outputs = load_phase5a_outputs(config)
    sensitivity, feasibility = run_phase5b_sensitivity(outputs["results"], outputs["analysis_dataset"], config, phase5a_config)
    for frame, path in [(sensitivity, config["outputs"]["sensitivity_results"]), (feasibility, config["outputs"]["sensitivity_feasibility"])]:
        output = resolve_project_path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(output, index=False)
    provenance = make_provenance_record("scripts/36_run_phase5b_sensitivity.py", [CONFIG_PATH, config["inputs"]["phase5a_results"], config["inputs"].get("phase5a_analysis_dataset", "")], {"sensitivity_rows": len(sensitivity), "feasibility_rows": len(feasibility)})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5b_sensitivity_provenance.json"))
    print(f"Phase 5B sensitivity complete: rows={len(sensitivity)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
