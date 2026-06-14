"""Run ds007823 Phase 3A preprocessing and threshold sensitivity."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_conditions import make_condition_epochs  # noqa: E402
from postcovid_eeg.ds007823_preprocessing import (  # noqa: E402
    apply_ds007823_epoch_rejection,
    compute_ds007823_qc_metrics,
    detect_ds007823_bad_channels,
    load_ds007823_raw,
    prepare_ds007823_raw_for_preprocessing,
)
from postcovid_eeg.phase3a_thresholds import (  # noqa: E402
    recommend_primary_threshold_without_group_effects,
    summarize_threshold_sensitivity,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.raw_download import is_primary_raw_file  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold-sensitivity", action="store_true")
    return parser.parse_args()


def _metadata_for_subject(selection: pd.DataFrame, subject_id: str) -> tuple[str, str]:
    row = selection[selection["subject_id"].astype(str) == subject_id]
    if row.empty:
        return "", ""
    return str(row["group_original"].iloc[0]), str(row["sex"].iloc[0])


def _condition_duration(
    condition_audit: pd.DataFrame, subject_id: str, condition: str
) -> tuple[float, str]:
    row = condition_audit[
        (condition_audit["subject_id"].astype(str) == subject_id)
        & (condition_audit["condition"].astype(str) == condition)
    ]
    if row.empty:
        return 0.0, "unsupported"
    return float(row["condition_duration_sec"].iloc[0]), str(row["support_status"].iloc[0])


def _bar(path: Path, frame: pd.DataFrame, x: str, y: str, title: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure()
    if not frame.empty and x in frame and y in frame:
        plt.bar(frame[x].astype(str), pd.to_numeric(frame[y], errors="coerce").fillna(0))
        plt.xticks(rotation=45, ha="right")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def main() -> int:
    args = parse_args()
    config = load_yaml(ROOT / "config" / "phase3a_ds007823.yaml")
    selection = pd.read_csv(resolve_project_path(config["outputs"]["selected_subjects"]))
    condition_audit = pd.read_csv(resolve_project_path(config["outputs"]["condition_audit"]))
    manifest = pd.read_csv(resolve_project_path(config["outputs"]["download_manifest"]))
    raw_files = manifest[
        manifest["local_path"].astype(str).map(is_primary_raw_file)
        & manifest["downloaded"].astype(bool)
    ]
    thresholds = (
        config["preprocessing"]["amplitude_rejection_uv_sensitivity"]
        if args.threshold_sensitivity
        else [config["preprocessing"]["amplitude_rejection_uv_primary"]]
    )
    primary = float(config["preprocessing"]["amplitude_rejection_uv_primary"])
    qc_rows = []
    sensitivity_rows = []
    raw_root = resolve_project_path(config["raw_pilot_root"])
    settings = config["preprocessing"]
    for _, row in raw_files.iterrows():
        subject_id = str(row["subject_id"])
        group_original, sex = _metadata_for_subject(selection, subject_id)
        raw_file = Path(str(row["local_path"]))
        raw = load_ds007823_raw(raw_file, raw_root)
        prepared = prepare_ds007823_raw_for_preprocessing(raw, config)
        bad_channels = detect_ds007823_bad_channels(
            prepared,
            flat_channel_std_uv_threshold=float(settings["flat_channel_std_uv_threshold"]),
            high_amplitude_channel_uv_threshold=float(
                settings["high_amplitude_channel_uv_threshold"]
            ),
        )
        base_epochs = {
            condition: make_condition_epochs(
                prepared,
                condition,
                epoch_length_sec=float(settings["epoch_length_sec"]),
                epoch_overlap=float(settings["epoch_overlap"]),
            )
            for condition in config["conditions"]["primary_conditions"]
        }
        for threshold in thresholds:
            for condition, epochs in base_epochs.items():
                duration, support = _condition_duration(condition_audit, subject_id, condition)
                epoch_copy = epochs.copy() if epochs is not None else None
                counts = apply_ds007823_epoch_rejection(
                    epoch_copy,
                    amplitude_rejection_uv=float(threshold),
                )
                row_data = compute_ds007823_qc_metrics(
                    subject_id=subject_id,
                    group_original=group_original,
                    sex=sex,
                    condition=condition,
                    raw_file=raw_file,
                    raw=raw,
                    prepared=prepared,
                    condition_duration_sec=duration,
                    bad_channels=bad_channels,
                    epoch_counts=counts,
                    threshold_uv=float(threshold),
                    config=config,
                    condition_support_status=support,
                )
                sensitivity_rows.append(row_data)
                if float(threshold) == primary:
                    qc_rows.append(row_data)
    qc = pd.DataFrame(qc_rows)
    sensitivity = summarize_threshold_sensitivity(sensitivity_rows)
    recommendation = recommend_primary_threshold_without_group_effects(sensitivity, primary)
    qc.to_csv(resolve_project_path(config["outputs"]["preprocessing_qc"]), index=False)
    sensitivity.to_csv(
        resolve_project_path(config["outputs"]["threshold_sensitivity"]), index=False
    )
    figures = resolve_project_path(config["figures_root"])
    _bar(figures / "raw_duration_summary.png", qc, "subject_id", "raw_duration_sec", "Raw duration")
    _bar(
        figures / "condition_duration_summary.png",
        qc,
        "subject_id",
        "condition_duration_sec",
        "Condition duration",
    )
    _bar(
        figures / "epoch_retention_summary.png",
        qc,
        "subject_id",
        "n_epochs_retained",
        "Retained epochs",
    )
    _bar(figures / "channel_count_summary.png", qc, "subject_id", "n_eeg_channels", "Channels")
    _bar(
        figures / "threshold_sensitivity_summary.png",
        sensitivity,
        "amplitude_rejection_uv",
        "median_clean_seconds",
        "Threshold sensitivity",
    )
    report = resolve_project_path("results/reports/phase3a_ds007823_qc_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Phase 3A ds007823 QC Report",
        "",
        "Technical QC only. No disease or group inference was performed.",
        "",
        f"- Primary threshold: {primary} uV",
        f"- Recommendation: {recommendation}",
        f"- QC rows: {len(qc)}",
        f"- Passing rows: {int((qc['qc_status'] == 'pass').sum()) if not qc.empty else 0}",
    ]
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    threshold_report = resolve_project_path(
        "results/reports/phase3a_ds007823_threshold_sensitivity_report.md"
    )
    threshold_report.write_text(
        "# Phase 3A ds007823 Threshold Sensitivity Report\n\n"
        "Threshold recommendation uses technical retention only, not group effects.\n\n"
        f"{recommendation}\n",
        encoding="utf-8",
    )
    provenance = make_provenance_record(
        "scripts/15_phase3a_run_ds007823_preprocessing.py",
        ["config/phase3a_ds007823.yaml"],
        {
            "qc_rows": len(qc),
            "threshold_rows": len(sensitivity_rows),
            "recommendation": recommendation,
        },
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3a_ds007823_preprocessing_provenance.json"),
    )
    print("Phase 3A ds007823 preprocessing complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
