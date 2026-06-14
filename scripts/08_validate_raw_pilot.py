"""Validate raw-pilot reading, event labels, and channel mappings."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.channel_mapping import (  # noqa: E402
    compare_raw_channels_to_metadata,
    infer_common_channel_candidates,
)
from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.event_validation import (  # noqa: E402
    audit_event_labels,
    identify_candidate_intertrial_windows,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.raw_reading import (  # noqa: E402
    failed_raw_summary,
    primary_raw_files_from_manifest,
    read_raw_pilot_file,
    summarize_raw_object,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="all", help="Dataset accession or all.")
    return parser.parse_args()


def _has_participant_rt(dataset: str, subject_id: str) -> bool:
    path = ROOT / "data" / "metadata" / dataset / "participants.tsv"
    if not path.exists():
        return False
    frame = pd.read_csv(path, sep="\t", dtype="string")
    if "participant_id" not in frame or "pvt_reaction_time" not in frame:
        return False
    match = frame.loc[frame["participant_id"] == subject_id, "pvt_reaction_time"]
    return bool(not match.empty and match.notna().any())


def _write_channel_report(channel_audit: pd.DataFrame) -> None:
    common = infer_common_channel_candidates(channel_audit)
    lines = [
        "# Phase 2 Channel Mapping Report",
        "",
        "This report uses raw pilot headers and channel metadata only.",
        "",
        f"- Provisional common channels: {', '.join(common['common_channels']) or 'none'}",
        f"- Status: {common['status']}",
        f"- Notes: {common['notes']}",
        "",
        "Questionable channel aliases were not forced.",
    ]
    output = resolve_project_path("results/reports/phase2_channel_mapping_report.md")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    config = load_yaml(ROOT / "config" / "raw_pilot.yaml")
    feature_config = load_yaml(ROOT / "config" / "features.yaml")
    manifest_path = resolve_project_path(config["outputs"]["raw_download_manifest"])
    if not manifest_path.exists():
        raise SystemExit("Raw download manifest missing. Run script 07 first.")
    manifest = pd.read_csv(manifest_path)
    if args.dataset != "all":
        manifest = manifest[manifest["dataset"] == args.dataset]
    raw_files = primary_raw_files_from_manifest(manifest)

    raw_rows = []
    event_rows = []
    channel_rows = []
    for _, row in raw_files.iterrows():
        dataset = str(row["dataset"])
        subject_id = str(row["subject_id"])
        raw_path = Path(str(row["local_path"]))
        bids_root = resolve_project_path(config["raw_pilot_root"]) / dataset
        try:
            raw, reader = read_raw_pilot_file(raw_path, bids_root=bids_root, preload=False)
            summary = summarize_raw_object(
                raw,
                dataset=dataset,
                subject_id=subject_id,
                raw_path=raw_path,
                reader_used=reader,
            )
            raw_rows.append(summary)
            labels = list(raw.annotations.description) if raw.annotations is not None else []
            gap_info = identify_candidate_intertrial_windows(raw.annotations.onset)
            event_rows.append(
                audit_event_labels(
                    dataset=dataset,
                    subject_id=subject_id,
                    task=str(summary.get("task", "")),
                    run=str(summary.get("run", "")),
                    observed_labels=labels,
                    has_participant_rt=_has_participant_rt(dataset, subject_id),
                    intertrial_gap_info=gap_info,
                )
            )
            channel_rows.append(
                compare_raw_channels_to_metadata(
                    dataset=dataset,
                    subject_id=subject_id,
                    raw_path=raw_path,
                    channel_names=list(raw.ch_names),
                    channel_types=raw.get_channel_types(),
                    candidate_groups=feature_config.get("candidate_common_channels", {}),
                )
            )
        except Exception as exc:
            raw_rows.append(
                failed_raw_summary(
                    dataset=dataset, subject_id=subject_id, raw_path=raw_path, error=str(exc)
                )
            )

    raw_audit = pd.DataFrame(raw_rows)
    event_audit = pd.concat(event_rows, ignore_index=True) if event_rows else pd.DataFrame()
    channel_audit = pd.concat(channel_rows, ignore_index=True) if channel_rows else pd.DataFrame()
    raw_audit.to_csv(resolve_project_path(config["outputs"]["raw_reading_audit"]), index=False)
    event_audit.to_csv(
        resolve_project_path(config["outputs"]["event_condition_audit"]), index=False
    )
    channel_audit.to_csv(
        resolve_project_path(config["outputs"]["channel_mapping_audit"]), index=False
    )
    _write_channel_report(channel_audit)
    provenance = make_provenance_record(
        "scripts/08_validate_raw_pilot.py",
        ["config/raw_pilot.yaml", "config/features.yaml"],
        {
            "dataset": args.dataset,
            "files_attempted": len(raw_files),
            "files_loaded": int((raw_audit.get("load_status") == "loaded").sum())
            if not raw_audit.empty
            else 0,
        },
    )
    write_provenance_json(
        provenance, resolve_project_path("results/logs/phase2_raw_reading_provenance.json")
    )
    print("Raw pilot validation complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
