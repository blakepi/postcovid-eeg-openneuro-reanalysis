"""Generate approved Phase 4A QC/readiness figures."""

# ruff: noqa: E501,E712,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.qc_visualization import generate_phase4a_qc_figures  # noqa: E402

CONFIG_PATH = "config/ds007823_qc_review.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    raw = pd.read_csv(resolve_project_path(config["inputs"]["raw_reading_audit"]))
    qc = pd.read_csv(resolve_project_path(config["inputs"]["preprocessing_qc"]))
    features = pd.read_csv(resolve_project_path(config["inputs"]["feature_table"]))
    subject_readiness = pd.read_csv(resolve_project_path("results/tables/phase4a_ds007823_subject_condition_readiness.csv"))
    attrition_by_group = pd.read_csv(resolve_project_path("results/tables/phase4a_ds007823_technical_attrition_by_group.csv"))
    attrition_by_sex = pd.read_csv(resolve_project_path("results/tables/phase4a_ds007823_technical_attrition_by_sex.csv"))
    figure_paths = generate_phase4a_qc_figures(
        raw=raw,
        qc=qc,
        features=features,
        subject_readiness=subject_readiness,
        attrition_by_group=attrition_by_group,
        attrition_by_sex=attrition_by_sex,
        output_dir=resolve_project_path("results/figures/phase4a_ds007823"),
    )
    provenance = make_provenance_record(
        "scripts/23_generate_phase4a_qc_figures.py",
        [CONFIG_PATH],
        {"figures": [str(path) for path in figure_paths], "raw_files_touched": False},
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4a_figures_provenance.json"))
    print(f"Generated {len(figure_paths)} Phase 4A figures.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

