"""Build Phase 5A analysis datasets after lock approval."""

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
from postcovid_eeg.phase5a_dataset import audit_phase5a_analysis_dataset, build_phase5a_analysis_dataset, build_phase5a_wide_dataset  # noqa: E402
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
    candidate = pd.read_csv(resolve_project_path(config["inputs"]["phase4b_candidate_features"]))
    dataset_long = build_phase5a_analysis_dataset(candidate, config)
    dataset_wide = build_phase5a_wide_dataset(dataset_long)
    audit = audit_phase5a_analysis_dataset(dataset_long, candidate)
    _write_csv(dataset_long, config["outputs"]["analysis_dataset_long"])
    _write_csv(dataset_wide, config["outputs"]["analysis_dataset_wide"])
    _write_csv(audit, config["outputs"]["dataset_construction_audit"])
    provenance = make_provenance_record(
        "scripts/31_build_phase5a_analysis_dataset.py",
        [CONFIG_PATH, *config["inputs"].values()],
        {"long_rows": len(dataset_long), "wide_rows": len(dataset_wide), "conditions": sorted(dataset_long["condition"].astype(str).unique().tolist())},
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5a_dataset_construction_provenance.json"))
    print(f"Phase 5A analysis datasets built: long_rows={len(dataset_long)}, wide_rows={len(dataset_wide)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
