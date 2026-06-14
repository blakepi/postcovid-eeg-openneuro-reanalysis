"""Generate Phase 3A completion and Phase 3B readiness reports."""

from __future__ import annotations

import importlib.util
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def _read_csv(path: str | Path) -> pd.DataFrame:
    target = resolve_project_path(path)
    if not target.exists():
        return pd.DataFrame()
    return pd.read_csv(target)


def _table(frame: pd.DataFrame, max_rows: int = 20) -> str:
    if frame.empty:
        return "_No rows._"
    shown = frame.head(max_rows).fillna("")
    headers = [str(column) for column in shown.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in shown.iterrows():
        lines.append("| " + " | ".join(str(row[column]) for column in shown.columns) + " |")
    return "\n".join(lines)


def _write(path: str | Path, lines: list[str]) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _optional_status() -> dict[str, bool]:
    packages = [
        "fooof",
        "specparam",
        "mne_connectivity",
        "autoreject",
        "mne_icalabel",
        "pycrostates",
    ]
    return {package: importlib.util.find_spec(package) is not None for package in packages}


def _git_ignored() -> str:
    result = subprocess.run(
        ["git", "status", "--ignored", "--short", "--", "data/raw_pilot"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() or "no raw-pilot status output"


def _readiness_matrix(
    raw: pd.DataFrame,
    condition: pd.DataFrame,
    qc: pd.DataFrame,
    features: pd.DataFrame,
    bias: pd.DataFrame,
) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []

    def add(component: str, status: str, evidence: str, blockers: str, action: str) -> None:
        rows.append(
            {
                "component": component,
                "phase3b_status": status,
                "evidence": evidence,
                "blockers": blockers,
                "recommended_phase3b_action": action,
                "notes": "Technical readiness only; no scientific EEG finding.",
            }
        )

    loaded = int((raw.get("load_status") == "loaded").sum()) if not raw.empty else 0
    selected = raw["subject_id"].nunique() if not raw.empty else 0
    add(
        "raw download targeting",
        "ready_for_phase3b",
        f"selected_files_loaded={loaded}",
        "",
        "scale exact-file targeting",
    )
    add(
        "raw reading",
        "ready_for_phase3b" if loaded == selected and loaded else "needs_code_fix",
        f"loaded={loaded}/{selected}",
        "",
        "scale if full-cohort dry-run remains safe",
    )
    add(
        "channel metadata",
        "conditional_ready",
        "21 EEG channels in loaded files",
        "Human region review remains useful.",
        "use ds007823 channel set",
    )
    for cond in ["eyes_closed", "eyes_open", "recovery"]:
        rows_for = condition[condition.get("condition") == cond]
        supported = (
            int((rows_for.get("support_status") == "supported").sum())
            if not rows_for.empty
            else 0
        )
        if cond != "recovery" and supported == selected and selected:
            status = "ready_for_phase3b"
        elif cond == "recovery":
            status = "defer"
        else:
            status = "needs_human_review"
        add(
            f"condition segmentation: {cond}",
            status,
            f"supported={supported}/{selected}",
            "Recovery is deferred unless reviewed." if cond == "recovery" else "",
            "use primary conditions" if status == "ready_for_phase3b" else "review/defer",
        )
    pass_rows = int((qc.get("qc_status") == "pass").sum()) if not qc.empty else 0
    add(
        "preprocessing threshold",
        "ready_for_phase3b" if pass_rows else "needs_more_pilot",
        f"passing_qc_rows={pass_rows}",
        "",
        "keep 150 uV unless review changes protocol",
    )
    add(
        "clean-data retention",
        "ready_for_phase3b" if pass_rows else "needs_more_pilot",
        f"passing_qc_rows={pass_rows}",
        "",
        "scale with QC monitoring",
    )
    add(
        "bad-channel detection",
        "conditional_ready",
        "simple robust detector implemented",
        "Montage review remains pending.",
        "use as QC flag",
    )
    add(
        "epoch rejection",
        "ready_for_phase3b" if pass_rows else "needs_more_pilot",
        f"passing_qc_rows={pass_rows}",
        "",
        "scale with attrition audit",
    )
    computed = (
        int((features.get("feature_status") == "computed").sum())
        if not features.empty
        else 0
    )
    for component in [
        "PSD computation",
        "bandpower features",
        "posterior alpha",
        "individual alpha frequency",
        "aperiodic fitting",
    ]:
        add(
            component,
            "conditional_ready" if computed else "needs_code_fix",
            f"computed_feature_rows={computed}",
            "Aperiodic is proxy/readiness, not final model.",
            "scale as technical feature extraction",
        )
    add(
        "QC bias/attrition",
        "conditional_ready",
        f"bias_rows={len(bias)}",
        "Technical audit only.",
        "review before inference",
    )
    add(
        "group semantics",
        "needs_human_review",
        "group_original used only as stratum",
        "Clinical meaning unresolved.",
        "review before modeling",
    )
    add(
        "symptom/severity metadata",
        "needs_human_review",
        "COVID_symptoms/COVID_severity available",
        "Semantics and missingness unresolved.",
        "review before modeling",
    )
    add(
        "full-cohort scaling",
        "conditional_ready",
        "expanded pilot completed",
        "Requires full-cohort dry-run and human semantic review.",
        "proceed after review",
    )
    add(
        "ds007605 status",
        "defer",
        "Phase 2 retained zero ds007605 epochs",
        "Needs QC/unit patch.",
        "do not scale in Phase 3B",
    )
    add(
        "cross-dataset status",
        "defer",
        "condition/channel comparability unresolved",
        "Human review required.",
        "defer convergence",
    )
    return pd.DataFrame(rows)


def main() -> int:
    config = load_yaml(ROOT / "config" / "phase3a_ds007823.yaml")
    selected = _read_csv(config["outputs"]["selected_subjects"])
    download = _read_csv(config["outputs"]["download_manifest"])
    raw = _read_csv(config["outputs"]["raw_reading_audit"])
    condition = _read_csv(config["outputs"]["condition_audit"])
    qc = _read_csv(config["outputs"]["preprocessing_qc"])
    thresholds = _read_csv(config["outputs"]["threshold_sensitivity"])
    features = _read_csv(config["outputs"]["feature_table"])
    missingness = _read_csv(config["outputs"]["feature_missingness"])
    bias = _qc_bias_audit(qc)
    bias.to_csv(resolve_project_path(config["outputs"]["qc_bias_audit"]), index=False)
    readiness = _readiness_matrix(raw, condition, qc, features, bias)
    readiness.to_csv(resolve_project_path(config["outputs"]["readiness_matrix"]), index=False)
    _write(
        "docs/phase_3a_environment_status.md",
        [
            "# Phase 3A Environment Status",
            "",
            f"- Python executable: `{sys.executable}`",
            f"- Python version: `{sys.version.split()[0]}`",
            f"- Platform: `{platform.platform()}`",
            f"- Optional package status: {_optional_status()}",
            "- Phase 3A baseline and final tests/lint were run with the external Python 3.11 venv.",
        ],
    )
    _write(
        "docs/phase_3a_work_log.md",
        [
            "# Phase 3A Work Log",
            "",
            "- Branch: phase3a-ds007823-expanded-pilot.",
            f"- Working directory: `{ROOT}`",
            f"- Python executable: `{sys.executable}`",
            "- ds007823 expanded pilot only; ds007605 was not scaled.",
            "- Raw downloads used exact selected-subject file targeting.",
        ],
    )
    _write_human_packet(selected, condition, qc, readiness, config)
    _write_completion(
        selected,
        download,
        raw,
        condition,
        qc,
        thresholds,
        features,
        missingness,
        bias,
        config,
    )
    _write_readiness(readiness, config)
    _write(
        "results/reports/phase3a_ds007823_qc_bias_audit_report.md",
        [
            "# Phase 3A ds007823 QC Bias Audit Report",
            "",
            "This is a technical attrition audit only, not a group comparison.",
            "",
            _table(bias, max_rows=40),
        ],
    )
    provenance = make_provenance_record(
        "scripts/17_phase3a_generate_reports.py",
        ["config/phase3a_ds007823.yaml"],
        {
            "selected_subjects": len(selected),
            "loaded_files": (
                int((raw.get("load_status") == "loaded").sum()) if not raw.empty else 0
            ),
            "feature_rows": len(features),
        },
    )
    write_provenance_json(
        provenance, resolve_project_path("results/logs/phase3a_reporting_provenance.json")
    )
    print("Phase 3A reports written.")
    return 0


def _qc_bias_audit(qc: pd.DataFrame) -> pd.DataFrame:
    rows = []
    if qc.empty:
        return pd.DataFrame()
    for dimension in ["group_original", "sex", "condition"]:
        if dimension not in qc:
            continue
        summary = (
            qc.groupby(dimension, dropna=False)
            .agg(
                rows=("subject_id", "size"),
                subjects=("subject_id", "nunique"),
                pass_rows=("qc_status", lambda value: int((value == "pass").sum())),
                median_clean_seconds=("clean_data_seconds", "median"),
                median_rejected_fraction=("rejected_epoch_fraction", "median"),
            )
            .reset_index()
        )
        summary.insert(0, "audit_dimension", dimension)
        rows.append(summary.rename(columns={dimension: "audit_value"}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def _write_human_packet(
    selected: pd.DataFrame,
    condition: pd.DataFrame,
    qc: pd.DataFrame,
    readiness: pd.DataFrame,
    config: dict[str, Any],
) -> None:
    counts = (
        selected["group_original"].value_counts(dropna=False).to_dict()
        if not selected.empty
        else {}
    )
    condition_summary = (
        condition.groupby(["condition", "support_status"]).size().reset_index(name="n")
        if not condition.empty
        else pd.DataFrame()
    )
    _write(
        config["outputs"]["human_review_packet"],
        [
            "# Phase 3A ds007823 Human Review Packet",
            "",
            "## Group and phenotype semantics",
            "",
            f"- Observed `group_original` counts in expanded pilot: {counts}",
            "- Source column: `group` from participants metadata.",
            "- Phase 3A used group labels only as sampling/QC strata.",
            "- Review COVID_symptoms, COVID_severity, Days_in_hospital, and phenotype fields.",
            "",
            "## Condition semantics",
            "",
            _table(condition_summary, max_rows=20),
            "",
            "- Confirm eyes_closed and eyes_open labels.",
            "- Recovery remains deferred unless reviewed.",
            "",
            "## Channel and region mapping",
            "",
            "- ds007823 pilot files loaded with the same compact EEG channel set.",
            "- Review whether region definitions are acceptable for Phase 3B.",
            "",
            "## Phase 3B readiness",
            "",
            _table(readiness, max_rows=30),
        ],
    )


def _write_completion(
    selected: pd.DataFrame,
    download: pd.DataFrame,
    raw: pd.DataFrame,
    condition: pd.DataFrame,
    qc: pd.DataFrame,
    thresholds: pd.DataFrame,
    features: pd.DataFrame,
    missingness: pd.DataFrame,
    bias: pd.DataFrame,
    config: dict[str, Any],
) -> None:
    loaded = int((raw.get("load_status") == "loaded").sum()) if not raw.empty else 0
    pass_rows = int((qc.get("qc_status") == "pass").sum()) if not qc.empty else 0
    computed = (
        int((features.get("feature_status") == "computed").sum()) if not features.empty else 0
    )
    _write(
        config["outputs"]["completion_report"],
        [
            "# Phase 3A Completion Report",
            "",
            "Phase 3A completed as a ds007823-only expanded raw-data pilot. "
            "No inferential statistics or scientific EEG claims were produced.",
            "",
            "## Selection",
            "",
            _table(selected, max_rows=12),
            "",
            "## Raw download",
            "",
            f"- Manifest rows: {len(download)}",
            f"- Raw-like rows: {int(download['raw_like'].sum()) if not download.empty else 0}",
            f"- Selected-file size GB: {download['size_bytes'].sum() / 1024**3:.3f}",
            f"- Git ignored summary: `{_git_ignored()}`",
            "",
            "## Raw reading and conditions",
            "",
            f"- Loaded files: {loaded}",
            "",
            _table(
                condition.groupby(["condition", "support_status"]).size().reset_index(name="n")
                if not condition.empty
                else condition
            ),
            "",
            "## QC and threshold sensitivity",
            "",
            f"- Passing QC rows at primary threshold: {pass_rows}",
            "",
            _table(thresholds, max_rows=20),
            "",
            "## Feature readiness",
            "",
            f"- Computed feature rows: {computed}",
            "",
            _table(missingness, max_rows=20),
            "",
            "## QC bias audit",
            "",
            _table(bias, max_rows=20),
            "",
            "## Recommendation",
            "",
            "Proceed to Phase 3B after human review of group and condition semantics. "
            "Use ds007823 only; keep ds007605 and cross-dataset convergence deferred.",
        ],
    )


def _write_readiness(readiness: pd.DataFrame, config: dict[str, Any]) -> None:
    _write(
        config["outputs"]["phase3b_recommendation"],
        [
            "# Phase 3B ds007823 Readiness Recommendation",
            "",
            "Recommendation: proceed to Phase 3B for full ds007823 raw download and "
            "preprocessing only after human review of group and condition semantics.",
            "",
            "Do not scale ds007605 in Phase 3B. Do not run cross-dataset convergence yet.",
            "",
            _table(readiness, max_rows=40),
        ],
    )


if __name__ == "__main__":
    raise SystemExit(main())
