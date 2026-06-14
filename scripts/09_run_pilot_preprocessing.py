"""Run conservative Phase 2 pilot preprocessing and QC summaries."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.pilot_preprocessing import (  # noqa: E402
    make_pilot_preprocessed_epochs,
    qc_status,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.raw_reading import (  # noqa: E402
    primary_raw_files_from_manifest,
    read_raw_pilot_file,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="all", help="Dataset accession or all.")
    return parser.parse_args()


def _write_bar(path: Path, frame: pd.DataFrame, x: str, y: str, title: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure()
    if not frame.empty and x in frame and y in frame:
        labels = frame[x].astype(str).tolist()
        values = pd.to_numeric(frame[y], errors="coerce").fillna(0).tolist()
        plt.bar(labels, values)
        plt.xticks(rotation=45, ha="right")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def _write_report(frame: pd.DataFrame) -> None:
    output = resolve_project_path("results/reports/phase2_raw_pilot_qc_report.md")
    output.parent.mkdir(parents=True, exist_ok=True)
    loaded = int((frame.get("preprocessing_status") == "completed").sum()) if not frame.empty else 0
    lines = [
        "# Phase 2 Raw Pilot QC Report",
        "",
        "This is a technical QC smoke test. It contains no inferential EEG claims.",
        "",
        f"- Files with completed pilot preprocessing: {loaded}",
        f"- Files attempted: {len(frame)}",
    ]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    config = load_yaml(ROOT / "config" / "raw_pilot.yaml")
    manifest = pd.read_csv(resolve_project_path(config["outputs"]["raw_download_manifest"]))
    if args.dataset != "all":
        manifest = manifest[manifest["dataset"] == args.dataset]
    raw_files = primary_raw_files_from_manifest(manifest)

    rows = []
    psd_dir = resolve_project_path("results/figures/pilot/psd_examples")
    psd_dir.mkdir(parents=True, exist_ok=True)
    for _, row in raw_files.iterrows():
        dataset = str(row["dataset"])
        subject_id = str(row["subject_id"])
        raw_path = Path(str(row["local_path"]))
        try:
            raw, _ = read_raw_pilot_file(
                raw_path,
                bids_root=resolve_project_path(config["raw_pilot_root"]) / dataset,
                preload=False,
            )
            epochs, metrics = make_pilot_preprocessed_epochs(raw, config)
            if len(epochs):
                spectrum = epochs.compute_psd(method="welch", fmin=1.0, fmax=45.0, verbose="ERROR")
                mean_psd = spectrum.get_data().mean(axis=(0, 1))
                plt.figure()
                plt.plot(spectrum.freqs, mean_psd)
                plt.xlabel("Frequency (Hz)")
                plt.ylabel("PSD")
                plt.title(f"{dataset} {subject_id} PSD smoke test")
                plt.tight_layout()
                plt.savefig(psd_dir / f"{dataset}_{subject_id}_psd.png")
                plt.close()
            rows.append(
                {
                    "dataset": dataset,
                    "subject_id": subject_id,
                    "raw_path": str(raw_path),
                    "preprocessing_status": "completed"
                    if len(epochs)
                    else "completed_no_retained_epochs",
                    "qc_status": qc_status(metrics, config),
                    "error": "",
                    **metrics,
                }
            )
        except Exception as exc:
            rows.append(
                {
                    "dataset": dataset,
                    "subject_id": subject_id,
                    "raw_path": str(raw_path),
                    "preprocessing_status": "failed",
                    "qc_status": "failed",
                    "error": str(exc),
                }
            )

    frame = pd.DataFrame(rows)
    output = resolve_project_path(config["outputs"]["pilot_qc_metrics"])
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    figures_root = resolve_project_path(config["figures_root"])
    _write_bar(
        figures_root / "raw_duration_summary.png",
        frame,
        "subject_id",
        "clean_seconds",
        "Clean seconds",
    )
    _write_bar(
        figures_root / "epoch_retention_summary.png",
        frame,
        "subject_id",
        "retained_epochs",
        "Retained epochs",
    )
    _write_bar(
        figures_root / "channel_count_summary.png",
        frame,
        "subject_id",
        "n_eeg_channels",
        "EEG channel count",
    )
    _write_report(frame)
    provenance = make_provenance_record(
        "scripts/09_run_pilot_preprocessing.py",
        ["config/raw_pilot.yaml"],
        {"dataset": args.dataset, "rows": len(frame)},
    )
    write_provenance_json(
        provenance, resolve_project_path("results/logs/phase2_pilot_preprocessing_provenance.json")
    )
    print("Pilot preprocessing complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
