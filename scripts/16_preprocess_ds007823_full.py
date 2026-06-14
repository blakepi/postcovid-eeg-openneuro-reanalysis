"""Run approved full-cohort ds007823 preprocessing and QC."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_full_preprocessing import (  # noqa: E402
    process_subject_conditions,
    validate_clean_time_table,
)
from postcovid_eeg.ds007823_semantics import (  # noqa: E402
    check_phase3b_permissions,
    load_ds007823_semantic_lock,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    check_phase3b_permissions(lock, "preprocessing")
    raw_audit = pd.read_csv(resolve_project_path(config["outputs"]["full_raw_reading_audit"]))
    raw_audit = raw_audit[raw_audit["load_success"].astype(bool)].copy()
    rows = []
    for _, raw_row in raw_audit.iterrows():
        raw_file = Path(str(raw_row["raw_file"]))
        events_path = raw_file.with_name(raw_file.name.replace("_eeg.edf", "_events.tsv"))
        try:
            subject_rows, _ = process_subject_conditions(
                raw_file=raw_file,
                raw_root=config["paths"]["raw_root"],
                events_path=events_path,
                subject_id=str(raw_row["subject_id"]),
                group_original=str(raw_row["group_original"]),
                group_harmonized=str(raw_row["group_harmonized"]),
                sex=str(raw_row["sex"]),
                semantic_lock=lock,
                config=config,
                return_epochs=False,
            )
            rows.extend(subject_rows)
        except Exception as exc:
            for condition in config["conditions"]["primary"]:
                rows.append(
                    {
                        "dataset": "ds007823",
                        "subject_id": raw_row["subject_id"],
                        "group_original": raw_row["group_original"],
                        "group_harmonized": raw_row["group_harmonized"],
                        "sex": raw_row["sex"],
                        "condition": condition,
                        "condition_support_status": "error",
                        "condition_duration_sec": 0,
                        "raw_duration_sec": raw_row.get("duration_sec", 0),
                        "sfreq_original": raw_row.get("sfreq", pd.NA),
                        "sfreq_processed": pd.NA,
                        "n_channels_raw": raw_row.get("n_channels", pd.NA),
                        "n_eeg_channels": raw_row.get("n_eeg_channels", pd.NA),
                        "n_bad_channels_detected": pd.NA,
                        "bad_channel_fraction": pd.NA,
                        "n_epochs_total": 0,
                        "n_epochs_retained": 0,
                        "rejected_epoch_fraction": 1.0,
                        "retained_epoch_seconds_naive": 0,
                        "effective_clean_data_seconds": 0,
                        "effective_clean_data_fraction_of_condition": 0,
                        "filter_low_hz": config["preprocessing"]["bandpass_hz"]["low"],
                        "filter_high_hz": config["preprocessing"]["bandpass_hz"]["high"],
                        "amplitude_rejection_uv": config["preprocessing"]["amplitude_rejection_uv"]["eeg"],
                        "reference": config["preprocessing"]["reference"],
                        "montage_status": "not_set_phase3b",
                        "qc_status": "preprocessing_failed",
                        "exclusion_reason": "preprocessing_failed",
                        "notes": str(exc),
                    }
                )
    qc = pd.DataFrame(rows)
    clean_audit = validate_clean_time_table(
        qc,
        tolerance_sec=float(config.get("clean_seconds", {}).get("tolerance_sec", 1.0)),
    )
    if not bool(clean_audit["invariant_pass"].all()) if not clean_audit.empty else False:
        qc.to_csv(resolve_project_path(config["outputs"]["full_preprocessing_qc"]), index=False)
        clean_audit.to_csv(resolve_project_path(config["outputs"]["full_clean_time_audit"]), index=False)
        raise RuntimeError("Clean-time invariant failed; stopping before feature extraction.")
    qc.to_csv(resolve_project_path(config["outputs"]["full_preprocessing_qc"]), index=False)
    inclusion = qc[[
        "dataset",
        "subject_id",
        "group_original",
        "group_harmonized",
        "sex",
        "condition",
        "condition_support_status",
        "qc_status",
        "exclusion_reason",
    ]].copy()
    inclusion.to_csv(resolve_project_path(config["outputs"]["full_condition_inclusion"]), index=False)
    clean_audit.to_csv(resolve_project_path(config["outputs"]["full_clean_time_audit"]), index=False)
    summary = qc.groupby(["condition", "qc_status"]).size().reset_index(name="n") if not qc.empty else pd.DataFrame()
    report = resolve_project_path("results/reports/phase3b_ds007823_full_preprocessing_qc_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    clean = pd.to_numeric(qc.get("effective_clean_data_seconds"), errors="coerce")
    rejected = pd.to_numeric(qc.get("rejected_epoch_fraction"), errors="coerce")
    report.write_text(
        "# Phase 3B ds007823 Full Preprocessing QC Report\n\n"
        "Technical QC only; not a biological or clinical comparison.\n\n"
        f"- QC rows: {len(qc)}\n"
        f"- Passing rows: {int((qc['qc_status'] == 'pass').sum()) if not qc.empty else 0}\n"
        f"- Effective clean seconds median: {clean.median()}\n"
        f"- Effective clean seconds range: {clean.min()} to {clean.max()}\n"
        f"- Rejected epoch fraction median: {rejected.median()}\n"
        f"- Clean-time invariant pass: {bool(clean_audit['invariant_pass'].all()) if not clean_audit.empty else False}\n\n"
        "## QC status by condition\n\n"
        f"{summary.to_csv(index=False) if not summary.empty else '_No rows._'}\n",
        encoding="utf-8",
    )
    provenance = make_provenance_record(
        "scripts/16_preprocess_ds007823_full.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"qc_rows": len(qc), "pass_rows": int((qc["qc_status"] == "pass").sum()) if not qc.empty else 0},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_full_preprocessing_provenance.json"),
    )
    print(f"QC rows: {len(qc)}")
    print(f"Pass rows: {int((qc['qc_status'] == 'pass').sum()) if not qc.empty else 0}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

