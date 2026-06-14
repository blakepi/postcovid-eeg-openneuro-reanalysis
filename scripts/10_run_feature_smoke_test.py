"""Compute non-inferential Phase 2 pilot feature smoke-test outputs."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.pilot_features import smoke_test_features_from_epochs  # noqa: E402
from postcovid_eeg.pilot_preprocessing import make_pilot_preprocessed_epochs  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.raw_reading import (  # noqa: E402
    primary_raw_files_from_manifest,
    read_raw_pilot_file,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="all", help="Dataset accession or all.")
    return parser.parse_args()


def _write_report(frame: pd.DataFrame) -> None:
    output = resolve_project_path("results/reports/phase2_feature_smoke_test_report.md")
    output.parent.mkdir(parents=True, exist_ok=True)
    computed = int((frame.get("feature_status") == "computed").sum()) if not frame.empty else 0
    lines = [
        "# Phase 2 Feature Smoke-Test Report",
        "",
        "Features are technical smoke-test outputs only. No group statistics were run.",
        "",
        f"- Feature rows computed: {computed}",
        f"- Rows attempted: {len(frame)}",
        "",
        "Aperiodic output is a log-log slope proxy for feasibility, not a final model fit.",
    ]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    config = load_yaml(ROOT / "config" / "raw_pilot.yaml")
    manifest = pd.read_csv(resolve_project_path(config["outputs"]["raw_download_manifest"]))
    if args.dataset != "all":
        manifest = manifest[manifest["dataset"] == args.dataset]
    raw_files = primary_raw_files_from_manifest(manifest)
    bands = config.get("frequency_bands", {})

    rows = []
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
            epochs, qc_metrics = make_pilot_preprocessed_epochs(raw, config)
            if len(epochs) == 0:
                rows.append(
                    {
                        "dataset": dataset,
                        "subject_id": subject_id,
                        "raw_path": str(raw_path),
                        "condition": "fixed_length_pilot",
                        "feature_status": "failed",
                        "error": "No retained epochs after conservative pilot rejection.",
                        "clean_seconds": qc_metrics.get("clean_seconds"),
                        "notes": "QC threshold review needed before feature computation.",
                    }
                )
                continue
            features = smoke_test_features_from_epochs(epochs, bands)
            rows.append(
                {
                    "dataset": dataset,
                    "subject_id": subject_id,
                    "raw_path": str(raw_path),
                    "condition": "fixed_length_pilot",
                    "error": "",
                    "clean_seconds": qc_metrics.get("clean_seconds"),
                    **features,
                }
            )
        except Exception as exc:
            rows.append(
                {
                    "dataset": dataset,
                    "subject_id": subject_id,
                    "raw_path": str(raw_path),
                    "condition": "fixed_length_pilot",
                    "feature_status": "failed",
                    "error": str(exc),
                    "notes": "Feature smoke test failed before computation.",
                }
            )

    frame = pd.DataFrame(rows)
    output = resolve_project_path(config["outputs"]["feature_smoke_test"])
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    _write_report(frame)
    provenance = make_provenance_record(
        "scripts/10_run_feature_smoke_test.py",
        ["config/raw_pilot.yaml"],
        {"dataset": args.dataset, "rows": len(frame)},
    )
    write_provenance_json(
        provenance, resolve_project_path("results/logs/phase2_feature_smoke_test_provenance.json")
    )
    print("Feature smoke test complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
