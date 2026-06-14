"""Validate full ds007823 raw reading and approved event-label support."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_full_preprocessing import event_label_audit_rows  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.raw_download import is_primary_raw_file  # noqa: E402
from postcovid_eeg.raw_reading import read_raw_pilot_file, summarize_raw_object  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def _sidecar(raw_file: Path, suffix: str) -> Path:
    return raw_file.with_name(raw_file.name.replace("_eeg.edf", suffix))


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    manifest = pd.read_csv(resolve_project_path(config["outputs"]["full_raw_download_manifest"]))
    subjects = pd.read_csv(resolve_project_path(config["outputs"]["full_subject_manifest"]))
    subject_lookup = subjects.set_index("subject_id", drop=False)
    raw_rows = manifest[
        manifest["local_path"].astype(str).map(is_primary_raw_file)
        & manifest["downloaded"].astype(bool)
    ].copy()
    audit_rows = []
    event_rows = []
    channel_rows = []
    raw_root = resolve_project_path(config["paths"]["raw_root"])
    for _, item in raw_rows.iterrows():
        subject_id = str(item["subject_id"])
        subject = subject_lookup.loc[subject_id]
        raw_file = Path(str(item["local_path"]))
        events_path = _sidecar(raw_file, "_events.tsv")
        channels_path = _sidecar(raw_file, "_channels.tsv")
        eeg_json_path = _sidecar(raw_file, "_eeg.json")
        try:
            raw, reader = read_raw_pilot_file(raw_file, bids_root=raw_root, preload=False)
            summary = summarize_raw_object(
                raw,
                dataset="ds007823",
                subject_id=subject_id,
                raw_path=raw_file,
                reader_used=reader,
            )
            load_success = True
            load_error = ""
            status = "loaded"
        except Exception as exc:
            raw = None
            summary = {}
            reader = ""
            load_success = False
            load_error = str(exc)
            status = "load_failed"
        row = {
            "dataset": "ds007823",
            "subject_id": subject_id,
            "group_original": subject.get("group_original", ""),
            "group_harmonized": subject.get("group_harmonized", ""),
            "sex": subject.get("sex", ""),
            "raw_file": str(raw_file),
            "load_success": load_success,
            "load_error": load_error,
            "reader_used": reader,
            "sfreq": summary.get("sampling_frequency", pd.NA),
            "duration_sec": summary.get("duration_sec", pd.NA),
            "n_channels": summary.get("n_channels", pd.NA),
            "n_eeg_channels": summary.get("n_eeg_channels", pd.NA),
            "reference_from_metadata": summary.get("reference", ""),
            "line_frequency": summary.get("line_frequency", pd.NA),
            "annotation_count": summary.get("annotation_count", 0),
            "observed_annotation_labels": summary.get("annotation_descriptions", ""),
            "events_available": events_path.exists(),
            "channels_tsv_available": channels_path.exists(),
            "eeg_json_available": eeg_json_path.exists(),
            "raw_validation_status": status,
            "notes": "Technical raw validation only; no inference.",
        }
        audit_rows.append(row)
        if channels_path.exists():
            channels = pd.read_csv(channels_path, sep="\t")
            channel_rows.append(
                {
                    "dataset": "ds007823",
                    "subject_id": subject_id,
                    "n_channel_rows": len(channels),
                    "channel_types": ";".join(sorted(channels.get("type", pd.Series(dtype=str)).astype(str).unique())),
                    "channels_tsv": str(channels_path),
                }
            )
        if load_success and events_path.exists():
            event_rows.extend(
                event_label_audit_rows(
                    subject_id=subject_id,
                    group_original=subject.get("group_original", ""),
                    group_harmonized=subject.get("group_harmonized", ""),
                    sex=subject.get("sex", ""),
                    events_path=events_path,
                    raw_duration_sec=float(summary["duration_sec"]),
                    semantic_lock=lock,
                )
            )
        else:
            for condition in ["eyes_closed", "eyes_open", "recovery"]:
                event_rows.append(
                    {
                        "dataset": "ds007823",
                        "subject_id": subject_id,
                        "group_original": subject.get("group_original", ""),
                        "group_harmonized": subject.get("group_harmonized", ""),
                        "sex": subject.get("sex", ""),
                        "condition": condition,
                        "approved_event_label": "",
                        "label_present": False,
                        "n_segments": 0,
                        "condition_duration_sec": 0,
                        "minimum_condition_duration_sec": 0,
                        "condition_support_status": "error",
                        "human_review_required": False,
                        "exclude_from_condition_specific_outputs": True,
                        "all_observed_labels": "",
                        "notes": load_error or "events unavailable",
                    }
                )
    raw_audit = pd.DataFrame(audit_rows)
    event_audit = pd.DataFrame(event_rows)
    channel_audit = pd.DataFrame(channel_rows)
    raw_audit.to_csv(resolve_project_path(config["outputs"]["full_raw_reading_audit"]), index=False)
    event_audit.to_csv(resolve_project_path(config["outputs"]["full_event_label_audit"]), index=False)
    channel_audit.to_csv(resolve_project_path(config["outputs"]["full_channel_audit"]), index=False)
    loaded = int(raw_audit["load_success"].sum()) if not raw_audit.empty else 0
    failed = int((~raw_audit["load_success"]).sum()) if not raw_audit.empty else 0
    condition_summary = event_audit.groupby(["condition", "condition_support_status"]).size().reset_index(name="n")
    report = resolve_project_path("results/reports/phase3b_ds007823_full_raw_validation_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(
        "# Phase 3B ds007823 Full Raw Validation Report\n\n"
        f"- Raw files attempted: {len(raw_audit)}\n"
        f"- Loaded: {loaded}\n"
        f"- Failed: {failed}\n"
        f"- Sampling rates: {sorted(pd.to_numeric(raw_audit['sfreq'], errors='coerce').dropna().unique().tolist())}\n"
        f"- EEG channel counts: {sorted(pd.to_numeric(raw_audit['n_eeg_channels'], errors='coerce').dropna().unique().tolist())}\n"
        f"- Duration range sec: {pd.to_numeric(raw_audit['duration_sec'], errors='coerce').min()} to {pd.to_numeric(raw_audit['duration_sec'], errors='coerce').max()}\n\n"
        "## Condition support\n\n"
        f"{condition_summary.to_csv(index=False)}\n"
        "Recovery is deferred. No inferential statistics were run.\n",
        encoding="utf-8",
    )
    provenance = make_provenance_record(
        "scripts/15_validate_ds007823_full_raw.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"loaded": loaded, "failed": failed, "condition_rows": len(event_audit)},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_full_raw_validation_provenance.json"),
    )
    print(f"Loaded: {loaded}; failed: {failed}")
    return 0 if loaded > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

