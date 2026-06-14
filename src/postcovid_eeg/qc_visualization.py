"""Matplotlib-only Phase 4A QC/readiness figure helpers."""

# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _prepare_output(path: str | Path) -> Path:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    return output


def plot_histogram(
    frame: pd.DataFrame,
    column: str,
    output_path: str | Path,
    *,
    title: str,
    xlabel: str | None = None,
) -> Path:
    """Save one histogram without seaborn or inferential overlays."""

    output = _prepare_output(output_path)
    values = pd.to_numeric(frame.get(column), errors="coerce").dropna()
    plt.figure()
    if not values.empty:
        plt.hist(values, bins=20)
    plt.title(title)
    plt.xlabel(xlabel or column)
    plt.ylabel("Rows")
    plt.tight_layout()
    plt.savefig(output)
    plt.close()
    return output


def plot_count_bar(
    frame: pd.DataFrame,
    category_column: str,
    output_path: str | Path,
    *,
    title: str,
    count_column: str = "n",
) -> Path:
    """Save one count/bar figure for technical QC summaries."""

    output = _prepare_output(output_path)
    plt.figure()
    if not frame.empty and category_column in frame:
        if count_column in frame:
            values = pd.to_numeric(frame[count_column], errors="coerce").fillna(0)
            labels = frame[category_column].astype(str)
        else:
            counts = frame[category_column].astype(str).value_counts().sort_index()
            labels = counts.index
            values = counts.values
        plt.bar(labels, values)
        plt.xticks(rotation=45, ha="right")
    plt.title(title)
    plt.ylabel("Rows")
    plt.tight_layout()
    plt.savefig(output)
    plt.close()
    return output


def generate_phase4a_qc_figures(
    *,
    raw: pd.DataFrame,
    qc: pd.DataFrame,
    features: pd.DataFrame,
    subject_readiness: pd.DataFrame,
    attrition_by_group: pd.DataFrame,
    attrition_by_sex: pd.DataFrame,
    output_dir: str | Path,
) -> list[Path]:
    """Generate the approved lightweight Phase 4A QC/readiness figures."""

    root = Path(output_dir)
    paths = [
        plot_histogram(raw, "duration_sec", root / "raw_duration_distribution.png", title="Raw duration distribution", xlabel="Duration (sec)"),
        plot_count_bar(qc, "condition_support_status", root / "condition_support_counts.png", title="Condition support counts"),
        plot_histogram(qc, "effective_clean_data_seconds", root / "effective_clean_seconds_distribution.png", title="Effective clean seconds distribution", xlabel="Effective clean seconds"),
        plot_histogram(qc, "rejected_epoch_fraction", root / "rejected_epoch_fraction_distribution.png", title="Rejected epoch fraction distribution", xlabel="Rejected epoch fraction"),
    ]
    qc_counts = qc.assign(label=qc["condition"].astype(str) + ":" + qc["qc_status"].astype(str))
    paths.append(plot_count_bar(qc_counts, "label", root / "qc_status_counts_by_condition.png", title="QC status counts by condition"))
    paths.append(plot_count_bar(features, "feature_status", root / "feature_status_counts.png", title="Feature status counts"))
    feature_coverage = features.assign(label=features["condition"].astype(str) + ":" + features["region"].astype(str))
    paths.append(plot_count_bar(feature_coverage, "label", root / "feature_coverage_by_condition.png", title="Feature coverage by condition and region"))
    paths.append(plot_count_bar(subject_readiness, "readiness_status", root / "subject_condition_readiness_counts.png", title="Subject-condition readiness counts"))
    group_plot = attrition_by_group.assign(label=attrition_by_group["group_original"].astype(str) + ":" + attrition_by_group["qc_status"].astype(str))
    paths.append(plot_count_bar(group_plot, "label", root / "technical_qc_attrition_by_group.png", title="Technical QC attrition only; not biological inference."))
    sex_plot = attrition_by_sex.assign(label=attrition_by_sex["sex"].astype(str) + ":" + attrition_by_sex["qc_status"].astype(str))
    paths.append(plot_count_bar(sex_plot, "label", root / "technical_qc_attrition_by_sex.png", title="Technical QC attrition only; not biological inference."))
    return paths
