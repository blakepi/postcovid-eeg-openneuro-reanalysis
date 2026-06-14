# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.phase5b_reporting import markdown_table, write_phase5b_report


def test_phase5b_report_generation(tmp_path) -> None:
    path = write_phase5b_report(tmp_path / "report.md", "Report", ["## Table", markdown_table(pd.DataFrame({"a": [1]}))])
    text = path.read_text(encoding="utf-8")

    assert "statistical review" in text
    assert "| a |" in text
