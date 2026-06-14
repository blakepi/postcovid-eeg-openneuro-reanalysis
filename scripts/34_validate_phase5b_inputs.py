"""Validate Phase 5B inputs and Phase 5A output boundaries."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.modeling_lock import load_modeling_lock, validate_modeling_lock_for_phase5a  # noqa: E402
from postcovid_eeg.phase5b_review import Phase5BValidationError, load_phase5a_outputs, validate_phase5a_outputs  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5b_statistical_review.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    phase5a_config = load_yaml(resolve_project_path(config["inputs"]["phase5a_config"]))
    semantic = load_ds007823_semantic_lock(phase5a_config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    validate_modeling_lock_for_phase5a(modeling_lock, semantic)
    missing = [path for path in config["inputs"].values() if path and not resolve_project_path(path).exists()]
    outputs = load_phase5a_outputs(config)
    try:
        validation = validate_phase5a_outputs(outputs["results"], outputs["diagnostics"], outputs["analysis_dataset"])
    except Phase5BValidationError as exc:
        validation = pd.DataFrame([{"check_name": "phase5b_validation", "status": "fail", "evidence": str(exc), "notes": "Phase 5B blocked because required Phase 5A boundaries failed."}])
    if missing:
        validation = pd.concat([validation, pd.DataFrame([{"check_name": "required_input_exists", "status": "fail", "evidence": ";".join(missing), "notes": "Missing required input files."}])], ignore_index=True)
    output = resolve_project_path(config["outputs"]["input_validation"])
    output.parent.mkdir(parents=True, exist_ok=True)
    validation.to_csv(output, index=False)
    provenance = make_provenance_record("scripts/34_validate_phase5b_inputs.py", [CONFIG_PATH, *[path for path in config["inputs"].values() if path]], {"status": "fail" if validation["status"].eq("fail").any() else "pass"})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5b_input_validation_provenance.json"))
    if validation["status"].eq("fail").any():
        print("Phase 5B input validation failed.")
        return 3
    print("Phase 5B input validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
