# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.one_shot_models import apply_fdr


def test_one_shot_fdr_keeps_nominal_separate_from_fdr() -> None:
    results = pd.DataFrame({"condition": ["eyes_open", "eyes_open"], "feature_family": ["f", "f"], "model_tier": ["m", "m"], "model_status": ["completed", "completed"], "p_value": [0.04, 0.20]})
    corrected = apply_fdr(results)

    assert corrected["q_value"].notna().all()
    assert not bool(corrected.loc[0, "reject_fdr_0_05"])
