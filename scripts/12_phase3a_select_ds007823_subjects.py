"""Select the Phase 3A ds007823 expanded pilot cohort."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.phase3a_selection import (  # noqa: E402
    select_ds007823_expanded_pilot,
    write_phase3a_selection_outputs,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=None, help="Requested selected subject count.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = load_yaml(ROOT / "config" / "phase3a_ds007823.yaml")
    n = args.n or int(config["selection"]["preferred_total_subjects"])
    selected = select_ds007823_expanded_pilot(n=n, config=config)
    output = write_phase3a_selection_outputs(selected, config)
    provenance = make_provenance_record(
        "scripts/12_phase3a_select_ds007823_subjects.py",
        ["config/phase3a_ds007823.yaml"],
        {
            "requested_n": n,
            "selected_n": len(selected),
            "subjects": selected["subject_id"].tolist(),
        },
    )
    write_provenance_json(
        provenance, resolve_project_path("results/logs/phase3a_selection_provenance.json")
    )
    print(f"Phase 3A ds007823 subjects written: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
