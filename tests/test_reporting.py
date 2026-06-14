import pandas as pd

from postcovid_eeg.reporting import (
    render_status_badge,
    write_markdown_table,
    write_phase0_summary_report,
)


def test_write_markdown_table_handles_empty_tables(tmp_path) -> None:
    path = tmp_path / "report.md"

    write_markdown_table(pd.DataFrame(columns=["a"]), path, title="Empty")

    assert "_No rows._" in path.read_text(encoding="utf-8")


def test_render_status_badge_expected_strings() -> None:
    assert render_status_badge("ok") == "[ok]"
    assert render_status_badge("not run") == "[not run]"


def test_write_phase0_summary_report_creates_file(tmp_path) -> None:
    path = tmp_path / "phase0.md"

    write_phase0_summary_report(
        path,
        {
            "provenance": {
                "timestamp_utc": "2026-06-13T00:00:00Z",
                "python_version": "Python 3.11",
            },
            "checks": [{"item": "README.md", "status": "complete"}],
            "warnings": [],
        },
    )

    text = path.read_text(encoding="utf-8")
    assert "Phase 0 Completion Report" in text
    assert "No raw EEG preprocessing" in text
