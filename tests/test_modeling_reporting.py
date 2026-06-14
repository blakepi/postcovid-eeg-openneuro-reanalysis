# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.modeling_reporting import (
    human_approval_checklist,
    markdown_table,
    write_report,
)


def test_modeling_report_is_created_and_states_no_inference(tmp_path) -> None:
    output = write_report(tmp_path / "report.md", "Report", ["## Checklist", human_approval_checklist()])
    text = output.read_text(encoding="utf-8")

    assert output.exists()
    assert "No inference was run" in text
    assert "Explicitly authorize Phase 5 inference" in text


def test_markdown_report_accepts_generated_sections(tmp_path) -> None:
    frame = pd.DataFrame({"component": ["modeling lock"], "status": ["blocked"]})
    output = write_report(tmp_path / "packet.md", "Packet", [markdown_table(frame)])

    assert "modeling lock" in output.read_text(encoding="utf-8")
