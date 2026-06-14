# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.one_shot_ds007605 import decide_ds007605_outcome


def test_ds007605_failed_or_pilot_only_rescue_defers_analysis() -> None:
    decision = decide_ds007605_outcome(pd.DataFrame(), pd.DataFrame({"status": ["loaded"], "p99_abs_uv": [10.0]}), pd.DataFrame({"subject_id": ["s1"], "retention_fraction": [0.5]}), pd.DataFrame({"group_original": ["withPCS"]}))

    assert not bool(decision.loc[decision["criterion"].eq("full_ds007605_analysis_ready"), "passed"].iloc[0])
