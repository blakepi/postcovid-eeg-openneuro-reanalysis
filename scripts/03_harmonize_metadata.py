"""Create preliminary harmonized metadata tables from verified local metadata."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import dataset_configs, load_config, resolve_project_path  # noqa: E402
from postcovid_eeg.harmonization import (  # noqa: E402
    STANDARD_COLUMNS,
    harmonize_metadata,
    infer_candidate_columns,
    validate_harmonized_metadata,
)
from postcovid_eeg.metadata import (  # noqa: E402
    load_participants_tsv,
    load_phenotype_tables,
    summarize_missingness,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="all", help="Dataset accession or all.")
    return parser.parse_args()


def _candidate_audit(
    accession: str, participants: pd.DataFrame, phenotype_tables: dict[str, pd.DataFrame]
) -> pd.DataFrame:
    merged = participants.copy()
    for name, table in phenotype_tables.items():
        if "participant_id" in table.columns:
            merged = merged.merge(
                table, on="participant_id", how="left", suffixes=("", f"__{name}")
            )
    candidates = infer_candidate_columns(merged)
    rows = [
        {
            "dataset": accession,
            "canonical_column": canonical,
            "candidate_columns": ",".join(columns),
            "decision": "requires_manual_review" if columns else "missing_in_current_metadata",
        }
        for canonical, columns in candidates.items()
    ]
    return pd.DataFrame(rows)


def _availability_flags(accession: str, participants: pd.DataFrame) -> dict[str, bool]:
    event_path = ROOT / "results" / "tables" / f"{accession}_events_summary.csv"
    task_path = ROOT / "results" / "tables" / f"{accession}_tasks_runs_summary.csv"
    event_text = event_path.read_text(encoding="utf-8").lower() if event_path.exists() else ""
    task_text = task_path.read_text(encoding="utf-8").lower() if task_path.exists() else ""
    participant_columns = [column.lower() for column in participants.columns]
    pvt_column_patterns = [
        r"pvt",
        r"reaction",
        r"(^|_)rt($|_)",
        r"lapse",
        r"vigilance",
        r"psychomotor",
    ]
    return {
        "pvt_available": "pvt" in event_text or "pvt" in task_text,
        "pvt_behavior_available": any(
            re.search(pattern, column)
            for column in participant_columns
            for pattern in pvt_column_patterns
        ),
        "resting_state_available": any(
            token in event_text or token in task_text
            for token in ["rest", "eyes_closed", "eyes_open", "eyes closed", "eyes open"]
        ),
        "eyes_closed_available": "eyes_closed" in event_text or "eyes closed" in event_text,
        "eyes_open_available": "eyes_open" in event_text or "eyes open" in event_text,
    }


def _harmonization_decisions(accession: str, harmonized: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column in STANDARD_COLUMNS:
        if column in {"dataset", "subject_id", "notes"}:
            continue
        source_column = harmonized.get(f"source_{column}_column", pd.Series([pd.NA])).iloc[0]
        mapped = pd.notna(source_column) or column.endswith("_available")
        if column in {"age", "sex"} and pd.notna(source_column):
            confidence = "high"
        elif column.endswith("_available"):
            confidence = "metadata_evidence_flag"
        elif pd.notna(source_column):
            confidence = "candidate_found_requires_review"
        else:
            confidence = "verified_absent_or_not_found_in_phase1_metadata"
        rows.append(
            {
                "dataset": accession,
                "harmonized_variable": column,
                "source_column": source_column,
                "mapped_in_preliminary_table": bool(mapped),
                "confidence": confidence,
                "notes": "No labels were recoded or harmonized in Phase 1.",
            }
        )
    return pd.DataFrame(rows)


def main() -> int:
    args = parse_args()
    config = load_config("datasets", ROOT / "config")
    datasets = dataset_configs(config)
    selected = sorted(datasets) if args.dataset == "all" else [args.dataset]
    unknown = set(selected) - set(datasets)
    if unknown:
        raise SystemExit(f"Unknown configured dataset(s): {', '.join(sorted(unknown))}")

    tables_root = ROOT / "results" / "tables"
    reports_root = ROOT / "results" / "reports"
    tables_root.mkdir(parents=True, exist_ok=True)
    reports_root.mkdir(parents=True, exist_ok=True)
    report_lines = [
        "# Metadata Harmonization Report",
        "",
        "This report is preliminary and does not force harmonization "
        "when source columns are absent.",
        "",
    ]
    processed = []
    warnings = []

    for accession in selected:
        root = resolve_project_path(datasets[accession]["local_metadata_dir"])
        participants = load_participants_tsv(root)
        phenotype_tables = load_phenotype_tables(root)
        if participants.empty:
            message = f"{accession}: participants.tsv missing or empty; harmonization skipped."
            warnings.append(message)
            report_lines.append(f"- {message}")
            print(message)
            continue

        harmonized = harmonize_metadata(accession, participants, phenotype_tables)
        flags = _availability_flags(accession, participants)
        for column, value in flags.items():
            harmonized[column] = value
            harmonized[f"source_{column}_column"] = "metadata evidence checked"
        missingness = summarize_missingness(participants)
        candidates = _candidate_audit(accession, participants, phenotype_tables)
        validation = validate_harmonized_metadata(harmonized)
        decisions = _harmonization_decisions(accession, harmonized)

        harmonized.to_csv(
            tables_root / f"{accession}_harmonized_metadata_preliminary.csv", index=False
        )
        missingness.to_csv(tables_root / f"{accession}_metadata_missingness.csv", index=False)
        candidates.to_csv(tables_root / f"{accession}_candidate_columns.csv", index=False)
        decisions.to_csv(
            tables_root / f"{accession}_harmonization_decisions.csv", index=False
        )
        validation.to_csv(
            tables_root / f"{accession}_harmonized_metadata_validation.csv", index=False
        )
        processed.append(accession)
        report_lines.extend(
            [
                f"## {accession}",
                "",
                f"- Participants retained: {len(harmonized)}",
                f"- Candidate columns table: `results/tables/{accession}_candidate_columns.csv`",
                f"- Decisions table: `results/tables/{accession}_harmonization_decisions.csv`",
                f"- Availability flags: {flags}",
                "",
            ]
        )

    (reports_root / "metadata_harmonization_report.md").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )
    provenance = make_provenance_record(
        "scripts/03_harmonize_metadata.py",
        ["config/datasets.yaml"],
        {"processed": processed, "warnings": warnings},
    )
    write_provenance_json(
        provenance, ROOT / "results" / "logs" / "metadata_harmonization_provenance.json"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
