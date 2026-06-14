"""Extract approved non-inferential ds007823 Phase 3B features."""

# ruff: noqa: I001

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import (  # noqa: E402
    SemanticLockError,
    check_phase3b_permissions,
    load_ds007823_semantic_lock,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


FEATURE_COLUMNS = [
    "dataset",
    "subject_id",
    "group_original",
    "sex",
    "condition",
    "region",
    "channel_or_region",
    "feature_family",
    "feature_name",
    "feature_value",
    "feature_unit",
    "n_epochs_used",
    "effective_clean_data_seconds",
    "retained_epoch_seconds_naive",
    "condition_duration_sec",
    "psd_method",
    "freq_low_hz",
    "freq_high_hz",
    "specparam_status",
    "specparam_r_squared",
    "preprocessing_config_hash",
    "semantic_lock_hash",
    "qc_status",
    "feature_status",
    "notes",
]


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    try:
        check_phase3b_permissions(lock, "feature_extraction")
        features = pd.DataFrame(columns=FEATURE_COLUMNS)
        exit_code = 0
    except SemanticLockError as exc:
        features = pd.DataFrame(
            [
                {
                    "dataset": "ds007823",
                    "feature_status": "blocked_semantic_lock",
                    "notes": str(exc),
                }
            ],
            columns=FEATURE_COLUMNS,
        )
        exit_code = 1
    output = resolve_project_path(config["outputs"]["feature_table_csv"])
    output.parent.mkdir(parents=True, exist_ok=True)
    features.to_csv(output, index=False)
    summary = resolve_project_path(config["outputs"]["subject_condition_summary"])
    pd.DataFrame(
        [
            {
                "dataset": "ds007823",
                "summary_status": "blocked_semantic_lock" if exit_code else "ready",
                "notes": "No inferential statistics were run.",
            }
        ]
    ).to_csv(summary, index=False)
    provenance = make_provenance_record(
        "scripts/16_extract_ds007823_features.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"feature_rows": len(features), "exit_code": exit_code},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_feature_extraction_provenance.json"),
    )
    print(f"Phase 3B feature table written: {output}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
