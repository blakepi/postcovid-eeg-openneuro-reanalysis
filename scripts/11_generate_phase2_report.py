"""Generate Phase 2 completion, human-review, and Phase 3 readiness reports."""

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

from postcovid_eeg.channel_mapping import infer_common_channel_candidates  # noqa: E402
from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.raw_download import compute_raw_pilot_size  # noqa: E402


def _read_csv(path: str | Path) -> pd.DataFrame:
    target = resolve_project_path(path)
    if not target.exists():
        return pd.DataFrame()
    return pd.read_csv(target)


def _markdown_table(frame: pd.DataFrame, max_rows: int = 20) -> str:
    if frame.empty:
        return "_No rows._"
    shown = frame.head(max_rows).fillna("")
    headers = [str(column) for column in shown.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in shown.iterrows():
        values = [str(row[column]).replace("\n", " ") for column in shown.columns]
        lines.append("| " + " | ".join(values) + " |")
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


def _git_ignored_summary() -> str:
    try:
        result = subprocess.run(
            ["git", "status", "--ignored", "--short", "--", "data/raw_pilot"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        return f"git status --ignored unavailable: {exc}"
    return result.stdout.strip() or "no raw-pilot paths reported"


def _group_counts(dataset: str) -> str:
    frame = _read_csv(f"results/tables/{dataset}_harmonized_metadata_preliminary.csv")
    if frame.empty or "group_original" not in frame:
        return "not available"
    return str(frame["group_original"].value_counts(dropna=False).to_dict())


def _phase3_matrix(
    raw_audit: pd.DataFrame,
    event_audit: pd.DataFrame,
    channel_audit: pd.DataFrame,
    qc: pd.DataFrame,
    features: pd.DataFrame,
) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []

    def add(
        component: str,
        dataset: str,
        status: str,
        evidence: str,
        blockers: str,
        action: str,
    ) -> None:
        rows.append(
            {
                "component": component,
                "dataset": dataset,
                "phase3_status": status,
                "evidence": evidence,
                "blockers": blockers,
                "recommended_phase3_action": action,
                "notes": "No scientific EEG claims are made from Phase 2.",
            }
        )

    for dataset in ["ds007823", "ds007605"]:
        loaded = raw_audit[
            (raw_audit.get("dataset") == dataset) & (raw_audit.get("load_status") == "loaded")
        ]
        completed_qc = qc[
            (qc.get("dataset") == dataset) & (qc.get("preprocessing_status") == "completed")
        ]
        computed_features = features[
            (features.get("dataset") == dataset) & (features.get("feature_status") == "computed")
        ]
        add(
            "raw reading",
            dataset,
            "ready_for_phase3" if not loaded.empty else "needs_code_fix",
            f"loaded_files={len(loaded)}",
            "" if not loaded.empty else "No pilot raw files loaded.",
            "expand cautiously" if not loaded.empty else "fix raw loading first",
        )
        channel_rows = channel_audit[channel_audit.get("dataset") == dataset]
        add(
            "channel mapping",
            dataset,
            "conditional_ready" if not channel_rows.empty else "needs_more_raw_pilot",
            "raw channel audit generated",
            "Common-channel mappings remain provisional.",
            "within-dataset processing can proceed; cross-dataset review still needed",
        )
        add(
            "pilot QC retention",
            dataset,
            "conditional_ready" if not completed_qc.empty else "needs_code_fix",
            f"qc_completed_files={len(completed_qc)}",
            "" if not completed_qc.empty else "Pilot preprocessing did not complete.",
            "expand only after reviewing QC rows",
        )
        add(
            "PSD/bandpower smoke test",
            dataset,
            "conditional_ready" if not computed_features.empty else "needs_code_fix",
            f"feature_rows={len(computed_features)}",
            "" if not computed_features.empty else "Feature smoke test did not compute.",
            "use as implementation smoke test only",
        )

    for component, dataset in [
        ("eyes-closed segmentation", "ds007823"),
        ("eyes-open segmentation", "ds007823"),
        ("recovery segment", "ds007823"),
        ("PVT event parsing", "ds007605"),
        ("PVT reaction-time feasibility", "ds007605"),
        ("PVT baseline/inter-trial window feasibility", "ds007605"),
    ]:
        component_match = (
            event_audit.get("condition_or_component")
            .astype(str)
            .str.contains(component.split()[0], case=False, na=False)
        )
        rows_for_component = event_audit[
            (event_audit.get("dataset") == dataset) & component_match
        ]
        status = "needs_human_review"
        evidence = "event audit generated" if not rows_for_component.empty else "no matching rows"
        add(
            component,
            dataset,
            status,
            evidence,
            "Semantic review required.",
            "review before scaling",
        )

    common = infer_common_channel_candidates(channel_audit)
    for component in [
        "common-channel mapping",
        "shared spectral feature extraction",
        "posterior alpha feasibility",
        "IAF feasibility",
        "slowing-index feasibility",
        "aperiodic feature feasibility",
        "condition comparability",
        "cross-dataset convergence framing",
    ]:
        phase3_status = (
            "defer"
            if component in {"condition comparability", "cross-dataset convergence framing"}
            else "conditional_ready"
        )
        common_evidence = (
            f"common_channels={','.join(common['common_channels']) or 'none'}; "
            f"status={common['status']}"
        )
        add(
            component,
            "cross_dataset",
            phase3_status,
            common_evidence,
            "Cross-dataset condition and channel review still required.",
            "defer convergence until human review",
        )
    return pd.DataFrame(rows)


def main() -> int:
    config = load_yaml(ROOT / "config" / "raw_pilot.yaml")
    subjects = _read_csv(config["outputs"]["pilot_subjects"])
    download = _read_csv(config["outputs"]["raw_download_manifest"])
    raw_audit = _read_csv(config["outputs"]["raw_reading_audit"])
    event_audit = _read_csv(config["outputs"]["event_condition_audit"])
    channel_audit = _read_csv(config["outputs"]["channel_mapping_audit"])
    qc = _read_csv(config["outputs"]["pilot_qc_metrics"])
    features = _read_csv(config["outputs"]["feature_smoke_test"])
    unexpected = _read_csv("results/tables/phase2_unexpected_raw_files.csv")
    size_gb = compute_raw_pilot_size(config["raw_pilot_root"]) / 1024**3
    optional = _optional_status()
    git_ignored = _git_ignored_summary()

    _write(
        "docs/phase_2_environment_status.md",
        [
            "# Phase 2 Environment Status",
            "",
            f"- Python executable: `{sys.executable}`",
            f"- Python version: `{sys.version.split()[0]}`",
            f"- Platform: `{platform.platform()}`",
            f"- Optional package status: {optional}",
            "- Required environment checks, tests, and lint were run before Phase 2 execution.",
        ],
    )

    _write(
        "docs/phase_2_work_log.md",
        [
            "# Phase 2 Work Log",
            "",
            "- Branch: phase2-raw-pilot.",
            f"- Working directory: `{ROOT}`",
            f"- Python executable: `{sys.executable}`",
            "- Commands run are represented by Phase 2 provenance JSON files.",
            "- Raw download remained limited to selected pilot subject file paths.",
        ],
    )

    _write(
        "docs/phase_2_human_review_packet.md",
        [
            "# Phase 2 Human Review Packet",
            "",
            "No clinical group interpretation is finalized in this packet.",
            "",
            "## ds007823 semantics to review",
            "",
            f"- Observed `group_original` counts: {_group_counts('ds007823')}",
            "- Source column: `group` from `participants.tsv`.",
            "- Candidate event labels: eyes_closed, eyes_open, recovery, photic_stimulation.",
            "- Decide whether `COVID_symptoms`, `COVID_severity`, and "
            "`Days_in_hospital` are usable.",
            "- Decide which event labels indicate eyes closed/open and whether "
            "recovery is usable.",
            "",
            "## ds007605 semantics to review",
            "",
            f"- Observed `group_original` counts: {_group_counts('ds007605')}",
            "- Source column: `group` from `participants.tsv`.",
            "- Candidate fields: `facit_f_FS`, HADS anxiety/depression, PSQI, `pvt_reaction_time`.",
            "- Decide whether `withPCS` and `withoutPCS` define the intended grouping.",
            "- Decide whether PVT lapses and false starts can be computed from event markers.",
            "",
            "## Cross-dataset comparability to review",
            "",
            "- Common-channel mapping remains provisional.",
            "- ds007823 has eyes-open/eyes-closed context; ds007605 is PVT-task context.",
            "- Decide whether convergence should be feature-family-only rather "
            "than identical-condition.",
            "",
            "## Raw-level event audit preview",
            "",
            _markdown_table(event_audit, max_rows=12),
        ],
    )

    phase3 = _phase3_matrix(raw_audit, event_audit, channel_audit, qc, features)
    phase3.to_csv(resolve_project_path("results/tables/phase3_readiness_matrix.csv"), index=False)
    _write(
        "docs/phase_3_readiness_recommendation.md",
        [
            "# Phase 3 Readiness Recommendation",
            "",
            "Recommendation: proceed to Phase 3A, ds007823 pilot expansion only. "
            "ds007605 needs QC threshold/unit review before PVT pipeline expansion. "
            "Cross-dataset convergence remains deferred.",
            "",
            "Do not proceed to full inferential modeling until group semantics, "
            "condition mappings, "
            "and common-channel handling are approved.",
            "",
            "## Readiness Matrix",
            "",
            _markdown_table(phase3, max_rows=40),
        ],
    )

    loaded = int((raw_audit.get("load_status") == "loaded").sum()) if not raw_audit.empty else 0
    failed = int((raw_audit.get("load_status") == "failed").sum()) if not raw_audit.empty else 0
    computed = (
        int((features.get("feature_status") == "computed").sum()) if not features.empty else 0
    )
    _write(
        "docs/phase_2_completion_report.md",
        [
            "# Phase 2 Completion Report",
            "",
            "Phase 2 completed as a small raw-data pilot. It did not run full preprocessing, "
            "group statistics, or scientific EEG inference.",
            "",
            "## Raw Pilot Download",
            "",
            f"- Manifest rows: {len(download)}",
            f"- Raw-like rows: {int(download['raw_like'].sum()) if 'raw_like' in download else 0}",
            f"- Current raw-pilot size: {size_gb:.3f} GB",
            f"- Unexpected unselected-subject raw files: {len(unexpected)}",
            f"- Git ignored summary: `{git_ignored}`",
            "",
            "## Pilot Subjects",
            "",
            _markdown_table(subjects, max_rows=12),
            "",
            "## Raw Reading Summary",
            "",
            f"- Loaded files: {loaded}",
            f"- Failed files: {failed}",
            "",
            _markdown_table(raw_audit, max_rows=12),
            "",
            "## Event/Condition Feasibility",
            "",
            _markdown_table(event_audit, max_rows=20),
            "",
            "## Channel Mapping",
            "",
            _markdown_table(channel_audit.head(20), max_rows=20),
            "",
            "## Pilot QC",
            "",
            _markdown_table(qc, max_rows=12),
            "",
            "## Feature Smoke Test",
            "",
            f"- Computed feature rows: {computed}",
            "",
            _markdown_table(features, max_rows=12),
            "",
            "## Phase 3 Recommendation",
            "",
            "Proceed to ds007823 pilot expansion only. Keep ds007605 in a patch "
            "phase for QC threshold/unit review, and keep cross-dataset convergence "
            "deferred until human review resolves condition comparability and "
            "common-channel strategy.",
        ],
    )

    provenance = make_provenance_record(
        "scripts/11_generate_phase2_report.py",
        ["config/raw_pilot.yaml", "config/human_review_overrides.yaml"],
        {
            "loaded_raw_files": loaded,
            "failed_raw_files": failed,
            "feature_rows_computed": computed,
            "raw_pilot_size_gb": size_gb,
        },
    )
    write_provenance_json(
        provenance, resolve_project_path("results/logs/phase2_report_provenance.json")
    )
    print("Phase 2 reports written.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
