"""Generate docs/phase_0_completion_report.md."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.reporting import write_phase0_summary_report  # noqa: E402


def _exists(path: str) -> dict[str, str]:
    full = ROOT / path
    return {"item": path, "status": "complete" if full.exists() else "missing"}


def main() -> int:
    required = [
        "README.md",
        "pyproject.toml",
        "environment.yml",
        "Makefile",
        "references.bib",
        "config/datasets.yaml",
        "config/preprocessing.yaml",
        "config/features.yaml",
        "config/stats.yaml",
        "config/paths.yaml",
        "docs/protocol.md",
        "docs/literature_review.md",
        "docs/methodology_review.md",
        "docs/data_dictionary_plan.md",
        "docs/analysis_decisions.md",
        "docs/risk_register.md",
        "scripts/00_check_environment.py",
        "scripts/01_download_metadata.py",
        "scripts/02_bids_inventory.py",
        "scripts/03_harmonize_metadata.py",
        "scripts/04_generate_phase0_report.py",
        "src/postcovid_eeg/config.py",
        "src/postcovid_eeg/provenance.py",
        "src/postcovid_eeg/openneuro_access.py",
        "src/postcovid_eeg/bids_inventory.py",
        "src/postcovid_eeg/metadata.py",
        "src/postcovid_eeg/harmonization.py",
        "src/postcovid_eeg/channels.py",
        "src/postcovid_eeg/features.py",
        "src/postcovid_eeg/qc.py",
        "src/postcovid_eeg/stats_plan.py",
        "src/postcovid_eeg/reporting.py",
        "tests/test_config.py",
        "tests/test_provenance.py",
        "tests/test_metadata.py",
        "tests/test_harmonization.py",
        "tests/test_channels.py",
        "tests/test_features.py",
        "tests/test_reporting.py",
        "tests/test_qc.py",
    ]
    checks = [_exists(path) for path in required]
    checklist_dir = ROOT / "docs" / "phase_checklists"
    phase_checklists = (
        sorted(checklist_dir.glob("phase_*_checklist.md")) if checklist_dir.exists() else []
    )
    checks.append(
        {
            "item": "docs/phase_checklists/phase_0_to_phase_10",
            "status": "complete" if len(phase_checklists) >= 11 else "missing",
        }
    )

    warnings = []
    if not (ROOT / "results" / "reports" / "environment_check.md").exists():
        warnings.append("Environment check report has not been generated in this run.")
    else:
        environment_text = (ROOT / "results" / "reports" / "environment_check.md").read_text(
            encoding="utf-8"
        )
        if "[missing]" in environment_text:
            warnings.append(
                "Environment check reports missing dependencies; see "
                "results/reports/environment_check.md."
            )
    if not any((ROOT / "results" / "tables").glob("*_file_manifest.csv")):
        warnings.append(
            "Dataset inventory tables are absent; metadata may not have been downloaded yet."
        )
    if not any((ROOT / "results" / "tables").glob("*_harmonized_metadata_preliminary.csv")):
        warnings.append(
            "Harmonized metadata tables are absent; participants.tsv files "
            "may not be available yet."
        )

    provenance = make_provenance_record("scripts/04_generate_phase0_report.py", ["config"])
    output = ROOT / "docs" / "phase_0_completion_report.md"
    write_phase0_summary_report(
        output, {"provenance": provenance, "checks": checks, "warnings": warnings}
    )
    write_provenance_json(provenance, ROOT / "results" / "logs" / "phase0_report_provenance.json")
    print(f"Phase 0 report written: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
