# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.phase5a_reporting import (
    generate_blocked_report,
    generate_phase5a_completion_report,
    generate_phase5a_human_stats_review_packet,
)


def test_phase5a_reporting_uses_guardrail_language(tmp_path) -> None:
    validation = pd.DataFrame({"phase5a_status": ["blocked"], "validation_error": ["not approved"]})
    blocked = generate_blocked_report(tmp_path / "blocked.md", validation, "not approved")
    complete = generate_phase5a_completion_report(tmp_path / "complete.md", ["Statistical outputs require later interpretation."])
    packet = generate_phase5a_human_stats_review_packet(tmp_path / "packet.md", ["Human review questions."])

    assert "No inference was run" in blocked.read_text(encoding="utf-8")
    assert "not causal, diagnostic, biomarker" in complete.read_text(encoding="utf-8")
    assert "Human review questions" in packet.read_text(encoding="utf-8")
