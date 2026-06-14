"""Validate full ds007823 raw reading after an approved full raw download."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_full_reading import validate_ds007823_full_raw_reading  # noqa: E402
from postcovid_eeg.ds007823_semantics import (  # noqa: E402
    SemanticLockError,
    check_phase3b_permissions,
    load_ds007823_semantic_lock,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    output = resolve_project_path(config["outputs"]["raw_reading_audit"])
    try:
        check_phase3b_permissions(lock, "raw_download")
    except SemanticLockError as exc:
        audit = pd.DataFrame(
            [
                {
                    "dataset": "ds007823",
                    "subject_id": "",
                    "raw_file": "",
                    "reader_used": "",
                    "load_success": False,
                    "load_error_if_any": str(exc),
                    "sfreq": pd.NA,
                    "duration_sec": pd.NA,
                    "n_channels": pd.NA,
                    "n_eeg_channels": pd.NA,
                    "reference": "",
                    "line_frequency": pd.NA,
                    "annotations_count": 0,
                    "events_count": 0,
                }
            ]
        )
        exit_code = 1
    else:
        manifest_path = resolve_project_path(config["outputs"]["raw_download_manifest"])
        manifest = pd.read_csv(manifest_path) if manifest_path.exists() else pd.DataFrame()
        audit = validate_ds007823_full_raw_reading(
            manifest,
            raw_root=config["paths"]["raw_root"],
        )
        exit_code = 0
    output.parent.mkdir(parents=True, exist_ok=True)
    audit.to_csv(output, index=False)
    provenance = make_provenance_record(
        "scripts/14_validate_ds007823_full_raw.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"audit_rows": len(audit), "exit_code": exit_code},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_raw_reading_provenance.json"),
    )
    print(f"Phase 3B raw-reading audit written: {output}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
