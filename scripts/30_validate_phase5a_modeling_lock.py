"""Validate Phase 5A modeling lock and block if not human-approved."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.modeling_lock import (  # noqa: E402
    ModelingLockError,
    compute_file_hash,
    load_modeling_lock,
    make_modeling_lock_validation_record,
    validate_modeling_lock_for_phase5a,
)
from postcovid_eeg.phase5a_reporting import generate_blocked_report  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5a_inference.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    semantic = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    error = ""
    try:
        validate_modeling_lock_for_phase5a(modeling_lock, semantic)
    except ModelingLockError as exc:
        error = str(exc)
    record = make_modeling_lock_validation_record(modeling_lock, semantic, validation_error=error)
    record["modeling_lock_hash"] = compute_file_hash(config["inputs"]["modeling_lock"])
    record["semantic_lock_hash"] = compute_file_hash(config["inputs"]["semantic_lock"])
    validation = pd.DataFrame([record])
    validation_path = resolve_project_path(config["outputs"]["lock_validation"])
    validation_path.parent.mkdir(parents=True, exist_ok=True)
    validation.to_csv(validation_path, index=False)
    provenance = make_provenance_record(
        "scripts/30_validate_phase5a_modeling_lock.py",
        [CONFIG_PATH, config["inputs"]["semantic_lock"], config["inputs"]["modeling_lock"]],
        {"phase5a_status": "blocked" if error else "approved", "validation_error": error, "modeling_lock_hash": record["modeling_lock_hash"]},
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5a_modeling_lock_validation_provenance.json"))
    if error:
        generate_blocked_report(resolve_project_path(config["outputs"]["blocked_report"]), validation, error)
        print(f"Phase 5A blocked: {error}")
        return 3
    print(f"Phase 5A modeling lock approved; hash={record['modeling_lock_hash']}; inference may proceed under config scope.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
