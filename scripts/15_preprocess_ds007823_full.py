"""Run approved full-cohort ds007823 preprocessing for Phase 3B."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_full_preprocessing import (  # noqa: E402
    run_ds007823_full_preprocessing,
    write_ds007823_preprocessing_qc,
)
from postcovid_eeg.ds007823_semantics import (  # noqa: E402
    SemanticLockError,
    load_ds007823_semantic_lock,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    try:
        qc = run_ds007823_full_preprocessing(semantic_lock=lock, config=config)
        exit_code = 0
    except SemanticLockError as exc:
        qc = pd.DataFrame(
            [
                {
                    "dataset": "ds007823",
                    "subject_id": "",
                    "group_original": "",
                    "sex": "",
                    "condition": "",
                    "qc_status": "blocked_semantic_lock",
                    "notes": str(exc),
                }
            ]
        )
        exit_code = 1
    output = write_ds007823_preprocessing_qc(qc, config["outputs"]["preprocessing_qc"])
    provenance = make_provenance_record(
        "scripts/15_preprocess_ds007823_full.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"qc_rows": len(qc), "exit_code": exit_code},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_preprocessing_provenance.json"),
    )
    print(f"Phase 3B preprocessing QC written: {output}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
