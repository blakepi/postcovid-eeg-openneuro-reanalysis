"""Audit Phase 5A design matrices before inference."""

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
from postcovid_eeg.phase5a_models import audit_planned_models  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5a_inference.yaml"


def _write_csv(frame: pd.DataFrame, path: str) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    semantic = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    validate_modeling_lock_for_phase5a(modeling_lock, semantic)
    dataset = pd.read_csv(resolve_project_path(config["outputs"]["analysis_dataset_long"]))
    audit, plan, skips = audit_planned_models(dataset, config)
    _write_csv(audit, config["outputs"]["design_matrix_audit"])
    _write_csv(plan, config["outputs"]["model_plan"])
    _write_csv(skips, config["outputs"]["model_skip_reasons"])
    provenance = make_provenance_record("scripts/32_audit_phase5a_designs.py", [CONFIG_PATH, config["outputs"]["analysis_dataset_long"]], {"planned_models": int((plan["model_status"] == "planned").sum()), "skipped_models": int((plan["model_status"] == "skipped").sum())})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5a_design_audit_provenance.json"))
    print(f"Phase 5A design audit complete: planned={int((plan['model_status'] == 'planned').sum())}, skipped={int((plan['model_status'] == 'skipped').sum())}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
