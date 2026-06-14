"""Extract non-inferential ds007823 Phase 3A feature-readiness rows."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_conditions import make_condition_epochs  # noqa: E402
from postcovid_eeg.ds007823_features import (  # noqa: E402
    compute_ds007823_psd_features,
    summarize_feature_missingness,
)
from postcovid_eeg.ds007823_preprocessing import (  # noqa: E402
    apply_ds007823_epoch_rejection,
    load_ds007823_raw,
    prepare_ds007823_raw_for_preprocessing,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.raw_download import is_primary_raw_file  # noqa: E402


def _metadata_for_subject(selection: pd.DataFrame, subject_id: str) -> tuple[str, str]:
    row = selection[selection["subject_id"].astype(str) == subject_id]
    if row.empty:
        return "", ""
    return str(row["group_original"].iloc[0]), str(row["sex"].iloc[0])


def main() -> int:
    config = load_yaml(ROOT / "config" / "phase3a_ds007823.yaml")
    selection = pd.read_csv(resolve_project_path(config["outputs"]["selected_subjects"]))
    manifest = pd.read_csv(resolve_project_path(config["outputs"]["download_manifest"]))
    raw_files = manifest[
        manifest["local_path"].astype(str).map(is_primary_raw_file)
        & manifest["downloaded"].astype(bool)
    ]
    settings = config["preprocessing"]
    threshold = float(settings["amplitude_rejection_uv_primary"])
    raw_root = resolve_project_path(config["raw_pilot_root"])
    rows = []
    psd_dir = resolve_project_path(config["figures_root"]) / "psd_examples"
    psd_dir.mkdir(parents=True, exist_ok=True)
    for _, raw_row in raw_files.iterrows():
        subject_id = str(raw_row["subject_id"])
        group_original, _ = _metadata_for_subject(selection, subject_id)
        raw_file = Path(str(raw_row["local_path"]))
        try:
            raw = load_ds007823_raw(raw_file, raw_root)
            prepared = prepare_ds007823_raw_for_preprocessing(raw, config)
            for condition in config["conditions"]["primary_conditions"]:
                epochs = make_condition_epochs(
                    prepared,
                    condition,
                    epoch_length_sec=float(settings["epoch_length_sec"]),
                    epoch_overlap=float(settings["epoch_overlap"]),
                )
                epochs, _, retained, _, clean_seconds = apply_ds007823_epoch_rejection(
                    epochs,
                    amplitude_rejection_uv=threshold,
                )
                if epochs is None or retained == 0:
                    rows.append(
                        {
                            "dataset": "ds007823",
                            "subject_id": subject_id,
                            "group_original": group_original,
                            "condition": condition,
                            "region": "all_eeg",
                            "channel_or_region": "",
                            "feature_family": "feature_readiness",
                            "feature_name": "epochs_available",
                            "feature_value": pd.NA,
                            "n_epochs_used": 0,
                            "clean_data_seconds": clean_seconds,
                            "sfreq_processed": float(prepared.info["sfreq"]),
                            "amplitude_rejection_uv": threshold,
                            "psd_method": "welch",
                            "feature_status": "failed",
                            "notes": "No retained epochs for feature extraction.",
                        }
                    )
                    continue
                feature_rows = compute_ds007823_psd_features(
                    epochs,
                    config=config,
                    subject_id=subject_id,
                    group_original=group_original,
                    condition=condition,
                    threshold_uv=threshold,
                )
                rows.extend(feature_rows.to_dict(orient="records"))
                if condition == "eyes_closed":
                    spectrum = epochs.compute_psd(method="welch", fmin=1, fmax=40, verbose="ERROR")
                    plt.figure()
                    plt.plot(spectrum.freqs, spectrum.get_data().mean(axis=(0, 1)))
                    plt.title(f"{subject_id} {condition} PSD")
                    plt.xlabel("Frequency (Hz)")
                    plt.ylabel("PSD")
                    plt.tight_layout()
                    plt.savefig(psd_dir / f"{subject_id}_{condition}_psd.png")
                    plt.close()
        except Exception as exc:
            rows.append(
                {
                    "dataset": "ds007823",
                    "subject_id": subject_id,
                    "group_original": group_original,
                    "condition": "",
                    "region": "all_eeg",
                    "channel_or_region": "",
                    "feature_family": "feature_readiness",
                    "feature_name": "raw_feature_extraction",
                    "feature_value": pd.NA,
                    "n_epochs_used": 0,
                    "clean_data_seconds": 0,
                    "sfreq_processed": pd.NA,
                    "amplitude_rejection_uv": threshold,
                    "psd_method": "welch",
                    "feature_status": "failed",
                    "notes": str(exc),
                }
            )
    feature_table = pd.DataFrame(rows)
    missingness = summarize_feature_missingness(feature_table)
    feature_table.to_csv(resolve_project_path(config["outputs"]["feature_table"]), index=False)
    missingness.to_csv(resolve_project_path(config["outputs"]["feature_missingness"]), index=False)
    report = resolve_project_path("results/reports/phase3a_ds007823_feature_readiness_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    computed = (
        int((feature_table["feature_status"] == "computed").sum())
        if not feature_table.empty
        else 0
    )
    lines = [
        "# Phase 3A ds007823 Feature Readiness Report",
        "",
        "Feature rows are implementation-readiness outputs only. No group comparisons were run.",
        "",
        f"- Feature rows: {len(feature_table)}",
        f"- Computed rows: {computed}",
        f"- Failed rows: {len(feature_table) - computed}",
        "- Primary supported families: bandpower, relative bandpower, spectral ratios, "
        "IAF, and aperiodic proxy where computable.",
    ]
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    provenance = make_provenance_record(
        "scripts/16_phase3a_extract_ds007823_features.py",
        ["config/phase3a_ds007823.yaml"],
        {"feature_rows": len(feature_table), "computed_rows": computed},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3a_ds007823_feature_extraction_provenance.json"),
    )
    print("Phase 3A ds007823 feature extraction complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
