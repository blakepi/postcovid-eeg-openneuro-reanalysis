"""Review full ds007823 Phase 3B QC and feature readiness without inference."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

NOTICE = "Technical QC attrition only; not a biological or clinical comparison."


def _write_csv(frame: pd.DataFrame, path: str) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)


def _hist(frame: pd.DataFrame, column: str, path: Path, title: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    values = pd.to_numeric(frame.get(column), errors="coerce").dropna()
    plt.figure()
    if len(values):
        plt.hist(values, bins=20)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def _bar(frame: pd.DataFrame, x: str, y: str, path: Path, title: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure()
    if not frame.empty:
        plt.bar(frame[x].astype(str), pd.to_numeric(frame[y], errors="coerce").fillna(0))
        plt.xticks(rotation=45, ha="right")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    qc = pd.read_csv(resolve_project_path(config["outputs"]["full_preprocessing_qc"]))
    features = pd.read_csv(resolve_project_path(config["outputs"]["full_feature_table_csv"]))
    by_condition = qc.groupby(["condition", "qc_status"], dropna=False).size().reset_index(name="n")
    by_group = (
        qc.groupby(["group_original", "qc_status"], dropna=False)
        .agg(
            rows=("subject_id", "size"),
            subjects=("subject_id", "nunique"),
            median_effective_clean_seconds=("effective_clean_data_seconds", "median"),
            median_rejected_epoch_fraction=("rejected_epoch_fraction", "median"),
        )
        .reset_index()
    )
    by_group["notes"] = NOTICE
    by_sex = (
        qc.groupby(["sex", "qc_status"], dropna=False)
        .agg(
            rows=("subject_id", "size"),
            subjects=("subject_id", "nunique"),
            median_effective_clean_seconds=("effective_clean_data_seconds", "median"),
            median_rejected_epoch_fraction=("rejected_epoch_fraction", "median"),
        )
        .reset_index()
    )
    by_sex["notes"] = NOTICE
    counts_condition = features.groupby(["condition", "feature_status"]).size().reset_index(name="n") if not features.empty else pd.DataFrame()
    counts_region = features.groupby(["region", "feature_status"]).size().reset_index(name="n") if not features.empty else pd.DataFrame()
    missing_by_feature = (
        features.groupby(["feature_family", "feature_name"], dropna=False)
        .agg(rows=("feature_value", "size"), missing_rows=("feature_value", lambda x: int(pd.isna(x).sum())))
        .reset_index()
        if not features.empty
        else pd.DataFrame(columns=["feature_family", "feature_name", "rows", "missing_rows"])
    )
    readiness = pd.DataFrame(
        [
            {
                "component": "semantic lock",
                "phase4_status": "ready_for_qc_review",
                "evidence": "human_approved lock validated",
                "blockers": "statistical modeling still requires future human approval",
                "recommended_phase4_action": "Phase 4A: full-cohort ds007823 QC and feature-readiness review only",
                "notes": "No inferential statistics in Phase 3B.",
            },
            {
                "component": "full preprocessing QC",
                "phase4_status": "needs_qc_review",
                "evidence": f"qc_rows={len(qc)}; pass_rows={int((qc['qc_status'] == 'pass').sum())}",
                "blockers": "review attrition before modeling",
                "recommended_phase4_action": "Review QC attrition and clean-time distributions.",
                "notes": NOTICE,
            },
            {
                "component": "feature table",
                "phase4_status": "needs_qc_review",
                "evidence": f"feature_rows={len(features)}",
                "blockers": "feature missingness/readiness review required",
                "recommended_phase4_action": "Freeze feature table only after QC review.",
                "notes": "No group effects were computed.",
            },
        ]
    )
    _write_csv(by_condition, "results/tables/phase3b_ds007823_full_qc_attrition_by_condition.csv")
    _write_csv(by_group, "results/tables/phase3b_ds007823_full_qc_attrition_by_group_technical.csv")
    _write_csv(by_sex, "results/tables/phase3b_ds007823_full_qc_attrition_by_sex_technical.csv")
    _write_csv(counts_condition, "results/tables/phase3b_ds007823_full_feature_counts_by_condition.csv")
    _write_csv(counts_region, "results/tables/phase3b_ds007823_full_feature_counts_by_region.csv")
    _write_csv(missing_by_feature, "results/tables/phase3b_ds007823_full_missingness_by_feature.csv")
    _write_csv(readiness, "results/tables/phase3b_ds007823_full_phase4_readiness_matrix.csv")
    _write_csv(readiness, "results/tables/phase4_ds007823_qc_review_readiness_matrix.csv")
    fig_root = resolve_project_path("results/figures/phase3b_ds007823/qc")
    _hist(qc, "raw_duration_sec", fig_root / "raw_duration_distribution.png", "Raw duration distribution")
    _hist(qc, "condition_duration_sec", fig_root / "condition_duration_distribution.png", "Condition duration distribution")
    _hist(qc, "effective_clean_data_seconds", fig_root / "effective_clean_data_distribution.png", "Effective clean data distribution")
    _hist(qc, "rejected_epoch_fraction", fig_root / "epoch_retention_distribution.png", "Rejected epoch fraction distribution")
    _hist(qc, "bad_channel_fraction", fig_root / "bad_channel_fraction_distribution.png", "Bad channel fraction distribution")
    _bar(missing_by_feature.head(30), "feature_name", "missing_rows", fig_root / "feature_missingness_counts.png", "Feature missingness counts")
    report = resolve_project_path("results/reports/phase3b_ds007823_full_qc_feature_readiness_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(
        "# Phase 3B ds007823 Full QC and Feature Readiness Report\n\n"
        f"{NOTICE}\n\n"
        "No biological interpretation is permitted. No statistical inference was performed.\n\n"
        f"- QC rows: {len(qc)}\n"
        f"- QC pass rows: {int((qc['qc_status'] == 'pass').sum()) if not qc.empty else 0}\n"
        f"- Feature rows: {len(features)}\n"
        f"- Feature families: {sorted(features['feature_family'].dropna().unique().tolist()) if not features.empty else []}\n"
        "- Recommendation: Phase 4A QC and feature-readiness review only.\n",
        encoding="utf-8",
    )
    provenance = make_provenance_record(
        "scripts/18_review_ds007823_full_qc_features.py",
        ["config/ds007823_full_preprocessing.yaml"],
        {"qc_rows": len(qc), "feature_rows": len(features)},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_full_qc_feature_review_provenance.json"),
    )
    print(f"QC rows: {len(qc)}; feature rows: {len(features)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

