"""Select Phase 2 raw-pilot subjects from harmonized Phase 1 metadata."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.pilot_selection import select_pilot_subjects, write_pilot_subjects  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="all", help="Dataset accession or all.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = load_yaml(ROOT / "config" / "raw_pilot.yaml")
    frame = select_pilot_subjects(args.dataset, ROOT / "config" / "raw_pilot.yaml")
    output = write_pilot_subjects(frame, config["outputs"]["pilot_subjects"])
    provenance = make_provenance_record(
        "scripts/06_select_pilot_subjects.py",
        ["config/raw_pilot.yaml", "results/tables/*_harmonized_metadata_preliminary.csv"],
        {
            "dataset": args.dataset,
            "selected_subjects": frame.groupby("dataset")["subject_id"].apply(list).to_dict()
            if not frame.empty
            else {},
        },
    )
    write_provenance_json(
        provenance, resolve_project_path("results/logs/phase2_pilot_selection_provenance.json")
    )
    print(f"Pilot subjects written: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
