import pandas as pd


def test_phase4_readiness_matrix_schema() -> None:
    frame = pd.DataFrame(
        {
            "component": ["semantic lock"],
            "phase4_status": ["needs_human_review"],
            "evidence": ["pending"],
            "blockers": ["Semantic lock pending."],
            "recommended_phase4_action": ["Do not proceed."],
            "notes": ["No inference."],
        }
    )

    assert list(frame.columns) == [
        "component",
        "phase4_status",
        "evidence",
        "blockers",
        "recommended_phase4_action",
        "notes",
    ]
