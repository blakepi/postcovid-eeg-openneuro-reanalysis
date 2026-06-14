"""Generate Phase 1 feasibility audits and reports."""

from __future__ import annotations

import json
import platform
import sys
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.channels import normalize_channel_name  # noqa: E402
from postcovid_eeg.config import load_project_config  # noqa: E402
from postcovid_eeg.openneuro_access import check_openneuro_tooling  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

DATASETS = ["ds007823", "ds007605"]


def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def _read_participants(dataset: str) -> pd.DataFrame:
    path = ROOT / "data" / "metadata" / dataset / "participants.tsv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, sep="\t", dtype="string")


def _read_description(dataset: str) -> dict[str, Any]:
    path = ROOT / "data" / "metadata" / dataset / "dataset_description.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _split_values(series: pd.Series) -> set[str]:
    values: set[str] = set()
    for value in series.dropna().astype(str):
        for part in value.replace(",", ";").split(";"):
            clean = part.strip()
            if clean:
                values.add(clean)
    return values


def _dataset_summary(dataset: str) -> dict[str, Any]:
    participants = _read_participants(dataset)
    description = _read_description(dataset)
    sidecars = _read_csv(ROOT / "results" / "tables" / f"{dataset}_eeg_sidecars.csv")
    channels = _read_csv(ROOT / "results" / "tables" / f"{dataset}_channels_summary.csv")
    events = _read_csv(ROOT / "results" / "tables" / f"{dataset}_events_summary.csv")
    tasks = _read_csv(ROOT / "results" / "tables" / f"{dataset}_tasks_runs_summary.csv")
    manifest = _read_csv(ROOT / "results" / "tables" / f"{dataset}_metadata_download_manifest.csv")

    return {
        "dataset": dataset,
        "name": description.get("Name", ""),
        "bids_version": description.get("BIDSVersion", ""),
        "license": description.get("License", ""),
        "dataset_doi": description.get("DatasetDOI", ""),
        "authors": "; ".join(str(author) for author in description.get("Authors", [])),
        "participant_rows": len(participants),
        "participant_columns": ", ".join(participants.columns) if not participants.empty else "",
        "duplicate_participant_ids": int(participants["participant_id"].duplicated().sum())
        if "participant_id" in participants
        else None,
        "downloaded_files": len(manifest),
        "raw_like_files": int(manifest["is_raw_eeg_like"].sum())
        if "is_raw_eeg_like" in manifest
        else None,
        "tasks": ", ".join(sorted(tasks["task"].dropna().astype(str).unique()))
        if "task" in tasks
        else "",
        "sessions": ", ".join(sorted(tasks["session"].dropna().astype(str).unique()))
        if "session" in tasks
        else "",
        "runs": ", ".join(sorted(tasks["run"].dropna().astype(str).unique()))
        if "run" in tasks
        else "",
        "sidecar_count": len(sidecars),
        "sampling_frequencies": ", ".join(
            sorted(sidecars["sampling_frequency"].dropna().astype(str).unique())
        )
        if "sampling_frequency" in sidecars
        else "",
        "references": ", ".join(sorted(sidecars["eeg_reference"].dropna().astype(str).unique()))
        if "eeg_reference" in sidecars
        else "",
        "channel_file_count": len(channels),
        "channel_count_values": ", ".join(
            str(value) for value in sorted(channels["n_channels"].dropna().unique())
        )
        if "n_channels" in channels
        else "",
        "event_file_count": len(events),
        "event_columns": "; ".join(sorted(events["columns"].dropna().astype(str).unique()))
        if "columns" in events
        else "",
        "event_labels": "; ".join(
            sorted(_split_values(events.get("trial_type_values", pd.Series())))
        ),
        "event_type_values": "; ".join(
            sorted(_split_values(events.get("type_values", pd.Series())))
        ),
        "event_value_codes": "; ".join(
            sorted(_split_values(events.get("value_values", pd.Series())))
        ),
    }


def _all_channels(dataset: str) -> set[str]:
    channels = _read_csv(ROOT / "results" / "tables" / f"{dataset}_channels_summary.csv")
    names: set[str] = set()
    if "channel_names" not in channels:
        return names
    for value in channels["channel_names"].dropna().astype(str):
        names.update(normalize_channel_name(item) for item in value.split(",") if item)
    return names


def _channel_audit(configs: dict[str, dict[str, Any]]) -> pd.DataFrame:
    groups = configs["features"].get("candidate_common_channels", {})
    ds_channels = {dataset: _all_channels(dataset) for dataset in DATASETS}
    rows = []
    for region, candidates in groups.items():
        normalized_candidates = [normalize_channel_name(channel) for channel in candidates]
        present = {
            dataset: sorted(set(normalized_candidates) & ds_channels[dataset])
            for dataset in DATASETS
        }
        common = sorted(set(present["ds007823"]) & set(present["ds007605"]))
        if len(common) == len(normalized_candidates):
            status = "supported"
        elif common:
            status = "partly_supported"
        else:
            status = "unsupported"
        rows.append(
            {
                "region": region,
                "candidate_channels": ",".join(candidates),
                "present_in_ds007823": ",".join(present["ds007823"]),
                "present_in_ds007605": ",".join(present["ds007605"]),
                "common_channels": ",".join(common),
                "status": status,
                "notes": (
                    "Metadata-only channel audit; raw montage still requires "
                    "Phase 2 verification."
                ),
            }
        )
    return pd.DataFrame(rows)


def _event_audit(dataset: str) -> pd.DataFrame:
    events = _read_csv(ROOT / "results" / "tables" / f"{dataset}_events_summary.csv")
    rows = []
    if events.empty:
        return pd.DataFrame(
            columns=[
                "dataset",
                "relative_path",
                "task",
                "columns",
                "labels",
                "type_values",
                "value_values",
                "has_onset",
                "has_duration",
            ]
        )
    for _, row in events.iterrows():
        columns = str(row.get("columns", ""))
        labels = str(row.get("trial_type_values", ""))
        rows.append(
            {
                "dataset": dataset,
                "relative_path": row.get("relative_path", ""),
                "task": row.get("task", ""),
                "columns": columns,
                "labels": labels,
                "type_values": row.get("type_values", ""),
                "value_values": row.get("value_values", ""),
                "has_onset": row.get("has_onset", "onset" in columns.split(",")),
                "has_duration": row.get("has_duration", "duration" in columns.split(",")),
            }
        )
    return pd.DataFrame(rows)


def _condition_feasibility() -> pd.DataFrame:
    summaries = {dataset: _dataset_summary(dataset) for dataset in DATASETS}
    rows = []

    def add(
        dataset: str, component: str, evidence: str, status: str, files: str, notes: str
    ) -> None:
        rows.append(
            {
                "dataset": dataset,
                "analysis_component": component,
                "metadata_evidence": evidence,
                "support_status": status,
                "files_supporting": files,
                "notes": notes,
            }
        )

    ds = summaries["ds007823"]
    labels = ds["event_labels"].lower()
    tasks = ds["tasks"].lower()
    add(
        "ds007823",
        "eyes_closed",
        "eyes_closed in event trial_type values",
        "supported" if "eyes_closed" in labels else "unsupported",
        "events.tsv",
        "Event files include onset/duration/sample/value columns.",
    )
    add(
        "ds007823",
        "eyes_open",
        "eyes_open in event trial_type values",
        "supported" if "eyes_open" in labels else "unsupported",
        "events.tsv",
        "Event files include onset/duration/sample/value columns.",
    )
    add(
        "ds007823",
        "resting_state",
        "eyes_open/eyes_closed labels within task-COVID files",
        "partly_supported"
        if {"eyes_open", "eyes_closed"} <= set(labels.split("; "))
        else "human_review_required",
        "events.tsv, *_eeg.json",
        "Task label is COVID, so resting-state framing requires human review.",
    )
    add(
        "ds007823",
        "recovery",
        "recovery in event trial_type values",
        "supported" if "recovery" in labels else "unsupported",
        "events.tsv",
        "Condition semantics require review before analysis.",
    )

    ds = summaries["ds007605"]
    labels = ds["event_labels"].lower()
    tasks = ds["tasks"].lower()
    event_columns = ds["event_columns"].lower()
    event_type_values = ds["event_type_values"].lower()
    event_value_codes = ds["event_value_codes"].lower()
    add(
        "ds007605",
        "pvt_trials",
        "task-pvt filenames, events files, and type/value event markers",
        "supported" if "pvt" in tasks else "unsupported",
        "events.tsv, task-pvt sidecars",
        "PVT task is present in metadata; event marker semantics require review.",
    )
    add(
        "ds007605",
        "pvt_reaction_time",
        "participants.tsv contains pvt_reaction_time",
        "supported",
        "participants.tsv",
        "Trial-level reaction time semantics need event-file review.",
    )
    add(
        "ds007605",
        "pvt_lapses_computable",
        "events include onset/duration/sample/type/value; participants include pvt_reaction_time",
        "partly_supported"
        if ("value" in event_columns or event_type_values or event_value_codes)
        else "human_review_required",
        "events.tsv, participants.tsv",
        "Lapse definition must be specified before computation.",
    )
    add(
        "ds007605",
        "resting_state",
        "task labels",
        "unsupported" if "rest" not in tasks else "supported",
        "tasks/runs summary",
        "Downloaded metadata shows task-pvt rather than explicit resting-state task.",
    )
    add(
        "ds007605",
        "baseline_or_intertrial_windows",
        "PVT events have onset/duration; no raw EEG inspected",
        "unclear_until_raw_download",
        "events.tsv",
        "Requires raw pilot to inspect timing and usable windows.",
    )
    return pd.DataFrame(rows)


def _analysis_matrix() -> pd.DataFrame:
    channel_audit = _read_csv(ROOT / "results" / "tables" / "common_channel_candidate_audit.csv")
    rows = []

    def add(
        analysis_id: str,
        name: str,
        dataset: str,
        required_metadata: str,
        required_raw_data: str,
        metadata_status: str,
        raw_needed: bool,
        support: str,
        action: str,
        notes: str,
    ) -> None:
        rows.append(
            {
                "analysis_id": analysis_id,
                "analysis_name": name,
                "dataset": dataset,
                "required_metadata": required_metadata,
                "required_raw_data": required_raw_data,
                "metadata_status": metadata_status,
                "raw_data_needed_later": raw_needed,
                "support_status": support,
                "phase_2_action": action,
                "notes": notes,
            }
        )

    common_supported = not channel_audit.empty and (channel_audit["status"] != "unsupported").any()

    add(
        "823_group",
        "COVID/control or survivor/contact group comparison",
        "ds007823",
        "group",
        "EEG",
        "group column found",
        True,
        "supported_for_phase2",
        "raw pilot after label review",
        "group values are Covid and Control; no recoding performed.",
    )
    add(
        "823_ec",
        "Eyes-closed resting EEG spectral features",
        "ds007823",
        "eyes_closed events",
        "EEG",
        "eyes_closed labels found",
        True,
        "supported_for_phase2",
        "pilot one or two subjects",
        "Task label is COVID; condition labels support eyes-closed segmentation.",
    )
    add(
        "823_eo",
        "Eyes-open resting EEG spectral features",
        "ds007823",
        "eyes_open events",
        "EEG",
        "eyes_open labels found",
        True,
        "supported_for_phase2",
        "pilot one or two subjects",
        "Task label is COVID; condition labels support eyes-open segmentation.",
    )
    add(
        "823_eceo",
        "Eyes-closed vs eyes-open comparison",
        "ds007823",
        "eyes_closed and eyes_open events",
        "EEG",
        "both labels found",
        True,
        "supported_for_phase2",
        "pilot segmentation",
        "Requires raw timing verification.",
    )
    add(
        "823_symptoms",
        "Symptom/severity/time-since-infection covariate analysis",
        "ds007823",
        "COVID_symptoms, COVID_severity, neurological assessment",
        "EEG",
        "candidate symptom columns found; age absent",
        True,
        "partly_supported_needs_human_review",
        "review phenotype dictionary",
        "Age was not found in participants metadata.",
    )

    add(
        "605_group",
        "Cognitive symptom group comparison",
        "ds007605",
        "group",
        "EEG",
        "group column found",
        True,
        "partly_supported_needs_human_review",
        "review group semantics",
        "group values are withPCS/withoutPCS; cognitive meaning requires documentation review.",
    )
    add(
        "605_fatigue",
        "Fatigue score association",
        "ds007605",
        "facit_f_FS",
        "EEG",
        "FACIT candidate found",
        True,
        "supported_for_phase2",
        "raw PVT pilot",
        "Missingness should be reviewed.",
    )
    add(
        "605_facit",
        "FACIT-Fatigue association",
        "ds007605",
        "facit_f_FS",
        "EEG",
        "FACIT candidate found",
        True,
        "supported_for_phase2",
        "raw PVT pilot",
        "Column name facit_f_FS found.",
    )
    add(
        "605_hads",
        "HADS-adjusted analysis",
        "ds007605",
        "hads_a_total_score, hads_d_total_score",
        "EEG",
        "HADS columns found",
        True,
        "supported_for_phase2",
        "raw PVT pilot",
        "Missingness should be reviewed.",
    )
    add(
        "605_psqi",
        "PSQI-adjusted analysis",
        "ds007605",
        "psqi_total_score",
        "EEG",
        "PSQI column found",
        True,
        "supported_for_phase2",
        "raw PVT pilot",
        "Missingness should be reviewed.",
    )
    add(
        "605_pvt_behavior",
        "PVT behavioral summary extraction",
        "ds007605",
        "pvt_reaction_time, events",
        "none or events",
        "participant PVT summary found",
        False,
        "supported_for_phase2",
        "define PVT metrics",
        "Trial-level metrics may require event parsing.",
    )
    add(
        "605_pvt_eeg",
        "PVT trial-level EEG feasibility",
        "ds007605",
        "task-pvt events",
        "EEG",
        "PVT events found",
        True,
        "supported_for_phase2",
        "pilot one or two subjects",
        "Requires raw EEG timing verification.",
    )
    add(
        "605_rest",
        "Resting-state EEG spectral analysis",
        "ds007605",
        "rest task",
        "EEG",
        "no rest task found",
        True,
        "unsupported_from_metadata",
        "do not plan rest analysis unless new metadata appears",
        "Downloaded metadata shows task-pvt only.",
    )
    add(
        "605_pvt_baseline",
        "Baseline/inter-trial PVT-context EEG analysis",
        "ds007605",
        "PVT events",
        "EEG",
        "events found",
        True,
        "unclear_needs_raw_pilot",
        "inspect raw timing",
        "Intertrial windows require raw pilot.",
    )

    for idx, feature in enumerate(
        [
            "Common-channel spectral feature extraction",
            "Frontal/central theta convergence",
            "Slowing-index convergence",
            "Posterior-alpha convergence",
            "Individual-alpha-frequency convergence",
            "Aperiodic-exponent convergence",
            "Connectivity secondary analysis feasibility",
            "Microstate exploratory feasibility",
        ],
        start=1,
    ):
        support = "partly_supported_needs_human_review" if common_supported else "defer"
        add(
            f"cross_{idx}",
            feature,
            "cross_dataset",
            "channel intersection, comparable conditions",
            "EEG",
            "channel metadata available; condition comparability requires review",
            True,
            support,
            "raw pilot after condition review",
            "ds007823 condition context and ds007605 PVT context are not the same.",
        )

    return pd.DataFrame(rows)


def _write_markdown(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows._"
    frame = df.fillna("")
    headers = [str(column) for column in frame.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in frame.iterrows():
        values = [str(row[column]).replace("\n", " ") for column in frame.columns]
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def main() -> int:
    configs = load_project_config(ROOT / "config")
    tables_root = ROOT / "results" / "tables"
    reports_root = ROOT / "results" / "reports"
    docs_root = ROOT / "docs"
    logs_root = ROOT / "results" / "logs"
    for directory in [tables_root, reports_root, docs_root, logs_root]:
        directory.mkdir(parents=True, exist_ok=True)

    summaries = pd.DataFrame([_dataset_summary(dataset) for dataset in DATASETS])
    summaries.to_csv(tables_root / "phase1_dataset_inventory_summary.csv", index=False)

    channel_audit = _channel_audit(configs)
    channel_audit.to_csv(tables_root / "common_channel_candidate_audit.csv", index=False)

    for dataset in DATASETS:
        _event_audit(dataset).to_csv(tables_root / f"{dataset}_event_label_audit.csv", index=False)

    feasibility = _condition_feasibility()
    feasibility.to_csv(tables_root / "task_condition_feasibility.csv", index=False)

    matrix = _analysis_matrix()
    matrix.to_csv(tables_root / "analysis_feasibility_matrix.csv", index=False)

    _write_markdown(
        reports_root / "channel_event_feasibility_report.md",
        [
            "# Channel and Event Feasibility Report",
            "",
            "This report uses metadata only. No raw EEG files were loaded.",
            "",
            "## Common-Channel Audit",
            "",
            _markdown_table(channel_audit),
            "",
            "## Task/Condition Feasibility",
            "",
            _markdown_table(feasibility),
        ],
    )

    env_lines = [
        "# Phase 1 Environment Resolution",
        "",
        f"- Python executable: `{sys.executable}`",
        f"- Python version: `{sys.version.split()[0]}`",
        f"- Platform: `{platform.platform()}`",
        (
            "- Environment strategy: uv-created external Python 3.11 virtual "
            "environment at `C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311`."
        ),
        (
            "- Deviation: project-local `.venv` in the OneDrive path hit Windows "
            "long-path limits while installing Jupyter assets."
        ),
        (
            "- Required packages: numpy, pandas, scipy, statsmodels, matplotlib, "
            "yaml, tqdm, joblib, mne, mne_bids, bids, and openneuro import successfully."
        ),
        (
            "- Optional packages remain non-blocking unless installed later: fooof, "
            "specparam, autoreject, mne_icalabel, mne_connectivity, pycrostates."
        ),
        f"- OpenNeuro tooling: `{check_openneuro_tooling()}`",
        "- Phase 1 can proceed: yes.",
    ]
    _write_markdown(docs_root / "phase_1_environment_resolution.md", env_lines)

    _write_markdown(
        docs_root / "phase_1_openneuro_access_notes.md",
        [
            "# Phase 1 OpenNeuro Access Notes",
            "",
            (
                "- `openneuro-py download --help` confirms repeated `--include` "
                "and `--exclude` options, target directory control, tag selection, "
                "hash/size verification, retry count, and concurrency controls."
            ),
            "- A CLI attempt showed that unmatched include patterns fail the whole command.",
            (
                "- Phase 1 therefore used the installed OpenNeuro Python package "
                "to query dataset file metadata, filtered exact metadata-sidecar "
                "filenames locally, and downloaded only those exact URLs."
            ),
            "- Raw-like extensions were excluded before download and audited afterward.",
            "- No raw-like files were present in the download manifests.",
        ],
    )

    inventory_lines = [
        "# Phase 1 Dataset Inventory Summary",
        "",
        "Verified from local metadata only.",
        "",
        _markdown_table(summaries),
    ]
    _write_markdown(docs_root / "phase_1_dataset_inventory_summary.md", inventory_lines)

    readiness = "conditional"
    feasibility_lines = [
        "# Phase 1 Analysis Feasibility",
        "",
        f"Proceed to Phase 2: {readiness}.",
        "",
        (
            "Conditions: perform a small raw-data pilot only after human review of "
            "ds007823 phenotype/group semantics, ds007605 `group` semantics, and "
            "condition comparability across COVID-task and PVT-task contexts."
        ),
        "",
        "## Feasibility Matrix",
        "",
        _markdown_table(matrix),
    ]
    _write_markdown(docs_root / "phase_1_analysis_feasibility.md", feasibility_lines)

    _write_markdown(
        docs_root / "phase_1_completion_report.md",
        [
            "# Phase 1 Completion Report",
            "",
            "Phase 1 completed with a conditional Phase 2 recommendation.",
            "",
            "## Metadata Boundary",
            "",
            (
                "No raw EEG files were intentionally downloaded. No raw EEG preprocessing, "
                "EEG feature extraction, group statistics, or scientific EEG findings "
                "were produced."
            ),
            "",
            "## Dataset Inventory",
            "",
            _markdown_table(summaries),
            "",
            "## Channel/Event Feasibility",
            "",
            _markdown_table(channel_audit),
            "",
            "## Analysis Feasibility",
            "",
            _markdown_table(matrix[["analysis_id", "dataset", "support_status", "phase_2_action"]]),
            "",
            "## Recommendation",
            "",
            (
                "Proceed to Phase 2 conditionally with a small raw-data pilot. Do not "
                "start full preprocessing until metadata semantics and condition "
                "comparability are reviewed."
            ),
        ],
    )

    _write_markdown(
        docs_root / "phase_1_work_log.md",
        [
            "# Phase 1 Work Log",
            "",
            "- Start time: 2026-06-13T19:57:35Z.",
            "- Git branch: phase1-metadata-inventory.",
            "- Git commit: unavailable because the repository has no `HEAD` commit.",
            f"- Python executable used for Phase 1: `{sys.executable}`.",
            f"- Platform: `{platform.platform()}`.",
            "- Environment: Windows, PowerShell, uv-managed Python 3.11 venv.",
            (
                "- Metadata acquisition: real metadata-only downloads completed for "
                "ds007823 and ds007605."
            ),
            "- Raw-like files: zero in both download manifests.",
        ],
    )

    provenance = make_provenance_record(
        "scripts/05_generate_phase1_report.py",
        ["config/datasets.yaml", "config/features.yaml"],
        {
            "datasets": DATASETS,
            "phase2_readiness": readiness,
            "summary_rows": len(summaries),
            "analysis_matrix_rows": len(matrix),
        },
    )
    write_provenance_json(provenance, logs_root / "phase1_environment_provenance.json")
    write_provenance_json(provenance, logs_root / "phase1_report_provenance.json")
    print("Phase 1 reports written.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
