"""Validate ds007823 Phase 3A raw files and condition segmentation."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_conditions import (  # noqa: E402
    apply_ds007823_event_annotations,
    audit_ds007823_annotations,
    write_condition_segmentation_report,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.raw_download import is_primary_raw_file  # noqa: E402
from postcovid_eeg.raw_reading import (  # noqa: E402
    failed_raw_summary,
    read_raw_pilot_file,
    summarize_raw_object,
)


def main() -> int:
    config = load_yaml(ROOT / "config" / "phase3a_ds007823.yaml")
    manifest = pd.read_csv(resolve_project_path(config["outputs"]["download_manifest"]))
    selected = pd.read_csv(resolve_project_path(config["outputs"]["selected_subjects"]))
    selected_subjects = set(selected["subject_id"].astype(str))
    raw_files = manifest[
        manifest["local_path"].astype(str).map(is_primary_raw_file)
        & manifest["downloaded"].astype(bool)
        & manifest["subject_id"].astype(str).isin(selected_subjects)
    ]
    raw_rows = []
    condition_rows = []
    raw_root = resolve_project_path(config["raw_pilot_root"])
    for _, row in raw_files.iterrows():
        subject_id = str(row["subject_id"])
        raw_file = Path(str(row["local_path"]))
        try:
            raw, reader = read_raw_pilot_file(raw_file, bids_root=raw_root, preload=False)
            raw = apply_ds007823_event_annotations(raw, raw_file)
            raw_rows.append(
                summarize_raw_object(
                    raw,
                    dataset="ds007823",
                    subject_id=subject_id,
                    raw_path=raw_file,
                    reader_used=reader,
                )
            )
            condition_rows.append(
                audit_ds007823_annotations(
                    raw=raw,
                    subject_id=subject_id,
                    raw_file=raw_file,
                    config=config,
                )
            )
        except Exception as exc:
            raw_rows.append(
                failed_raw_summary(
                    dataset="ds007823",
                    subject_id=subject_id,
                    raw_path=raw_file,
                    error=str(exc),
                )
            )
    raw_audit = pd.DataFrame(raw_rows)
    condition_audit = (
        pd.concat(condition_rows, ignore_index=True) if condition_rows else pd.DataFrame()
    )
    raw_audit.to_csv(resolve_project_path(config["outputs"]["raw_reading_audit"]), index=False)
    condition_audit.to_csv(resolve_project_path(config["outputs"]["condition_audit"]), index=False)
    write_condition_segmentation_report(
        condition_audit,
        resolve_project_path("results/reports/phase3a_ds007823_condition_segmentation_report.md"),
    )
    provenance = make_provenance_record(
        "scripts/14_phase3a_validate_ds007823_raw.py",
        ["config/phase3a_ds007823.yaml"],
        {
            "files_attempted": len(raw_files),
            "files_loaded": int((raw_audit["load_status"] == "loaded").sum())
            if not raw_audit.empty
            else 0,
        },
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3a_ds007823_raw_validation_provenance.json"),
    )
    print("Phase 3A ds007823 raw validation complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
