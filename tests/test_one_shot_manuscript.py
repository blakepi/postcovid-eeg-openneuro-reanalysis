# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.one_shot_manuscript import manuscript_text


def test_manuscript_contains_required_sections_and_guardrails() -> None:
    summary = pd.DataFrame({"condition": ["eyes_closed", "eyes_open"], "nominal_p_lt_0_05": [0, 1], "fdr_q_lt_0_05": [0, 0]})
    text = manuscript_text(summary, "deferred", "deferred")

    assert "## Abstract" in text
    assert "## Methods" in text
    assert "No positive biomarker" in text
