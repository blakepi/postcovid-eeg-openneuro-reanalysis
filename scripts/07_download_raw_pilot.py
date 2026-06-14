"""Plan or execute exact-file raw downloads for selected Phase 2 pilot subjects."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.raw_download import (  # noqa: E402
    check_for_unexpected_raw_files,
    compute_raw_pilot_size,
    download_raw_pilot_files,
    enforce_download_cap,
    identify_required_raw_files_for_pilot,
    manifest_public_columns,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="all", help="Dataset accession or all.")
    parser.add_argument("--dry-run", action="store_true", help="Plan exact-file downloads only.")
    parser.add_argument("--execute", action="store_true", help="Execute exact-file downloads.")
    return parser.parse_args()


def _write_plan_doc(frame: pd.DataFrame, execute: bool, unexpected: pd.DataFrame) -> None:
    total_gb = frame["size_bytes"].sum() / 1024**3 if not frame.empty else 0.0
    raw_like = int(frame["raw_like"].sum()) if "raw_like" in frame else 0
    by_dataset = (
        frame.groupby("dataset")["subject_id"].nunique().to_dict() if not frame.empty else {}
    )
    lines = [
        "# Phase 2 Raw Download Plan",
        "",
        "This plan is limited to selected pilot subjects and exact OpenNeuro file paths.",
        "",
        f"- Mode: {'execute' if execute else 'dry-run'}",
        f"- Planned/downloaded rows: {len(frame)}",
        f"- Raw-like file rows: {raw_like}",
        f"- Total selected-file size: {total_gb:.3f} GB",
        f"- Subjects by dataset: {by_dataset}",
        f"- Unexpected raw files for unselected subjects: {len(unexpected)}",
        "",
        "No full-dataset download is permitted by this script.",
    ]
    output = resolve_project_path("docs/phase_2_raw_download_plan.md")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    if args.dry_run and args.execute:
        raise SystemExit("Choose only one of --dry-run or --execute.")
    execute = bool(args.execute)

    config = load_yaml(ROOT / "config" / "raw_pilot.yaml")
    subjects_path = resolve_project_path(config["outputs"]["pilot_subjects"])
    if not subjects_path.exists():
        raise SystemExit(
            "Pilot subjects are missing. Run scripts/06_select_pilot_subjects.py first."
        )
    subjects = pd.read_csv(subjects_path)
    datasets = sorted(subjects["dataset"].unique()) if args.dataset == "all" else [args.dataset]
    subjects = subjects[subjects["dataset"].isin(datasets) & subjects["selected"].astype(bool)]

    frames = []
    for dataset, group in subjects.groupby("dataset", sort=True):
        frame = identify_required_raw_files_for_pilot(
            dataset,
            group["subject_id"].dropna().astype(str).tolist(),
            raw_pilot_root=config["raw_pilot_root"],
        )
        frames.append(frame)
    combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    max_gb = float(config["download_safety"]["max_total_raw_pilot_size_gb"])
    enforce_download_cap(combined, max_gb)
    combined = download_raw_pilot_files(combined, execute=execute)

    selected_map = {
        dataset: set(group["subject_id"].dropna().astype(str))
        for dataset, group in subjects.groupby("dataset")
    }
    unexpected = check_for_unexpected_raw_files(config["raw_pilot_root"], selected_map)

    manifest = manifest_public_columns(combined)
    manifest_path = resolve_project_path(config["outputs"]["raw_download_manifest"])
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest.to_csv(manifest_path, index=False)
    unexpected_path = resolve_project_path("results/tables/phase2_unexpected_raw_files.csv")
    unexpected.to_csv(unexpected_path, index=False)
    _write_plan_doc(manifest, execute, unexpected)

    provenance = make_provenance_record(
        "scripts/07_download_raw_pilot.py",
        ["config/raw_pilot.yaml", "results/tables/phase2_pilot_subjects.csv"],
        {
            "execute": execute,
            "dataset": args.dataset,
            "manifest_rows": len(manifest),
            "raw_like_rows": int(manifest["raw_like"].sum()) if "raw_like" in manifest else 0,
            "raw_pilot_size_bytes": compute_raw_pilot_size(config["raw_pilot_root"]),
            "unexpected_raw_files": len(unexpected),
        },
    )
    write_provenance_json(
        provenance, resolve_project_path("results/logs/phase2_raw_download_provenance.json")
    )
    mode = "executed" if execute else "dry-run planned"
    print(f"Raw pilot download {mode}: {manifest_path}")
    if len(unexpected):
        raise SystemExit("Unexpected raw files were found for unselected subjects.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
