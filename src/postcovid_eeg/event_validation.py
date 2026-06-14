"""Event and condition feasibility checks for the Phase 2 raw pilot."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd


def _labels_to_text(labels: str | Iterable[str]) -> str:
    if isinstance(labels, str):
        return labels.lower()
    return ";".join(str(label) for label in labels).lower()


def infer_ds007823_condition_candidates(labels: str | Iterable[str]) -> dict[str, str]:
    """Classify ds007823 condition labels from raw annotations/events."""

    text = _labels_to_text(labels)
    return {
        "eyes_closed": "supported"
        if "eyes_closed" in text or "eyes closed" in text
        else "unsupported",
        "eyes_open": "supported"
        if "eyes_open" in text or "eyes open" in text
        else "unsupported",
        "recovery": "supported" if "recovery" in text else "unsupported",
    }


def infer_ds007605_pvt_candidates(labels: str | Iterable[str], task: str = "") -> dict[str, str]:
    """Classify ds007605 PVT event candidates without final behavioral definitions."""

    text = _labels_to_text(labels)
    task_text = str(task).lower()
    trial = "trial start" in text or "trial" in text or "pvt" in task_text
    response = "response" in text or "button" in text or "bp" in text
    return {
        "pvt_trials": "supported" if trial else "unsupported",
        "pvt_responses": "partly_supported" if response else "unclear_until_review",
        "pvt_lapses": "partly_supported" if trial else "unclear_until_review",
    }


def identify_candidate_intertrial_windows(
    annotation_onsets: Iterable[float],
    min_gap_sec: float = 4.0,
) -> dict[str, float | int | bool]:
    """Estimate whether annotation gaps could support baseline/intertrial windows."""

    onsets = np.array(sorted(float(value) for value in annotation_onsets), dtype=float)
    if len(onsets) < 2:
        return {"candidate_gap_count": 0, "max_gap_sec": 0.0, "has_candidate_windows": False}
    gaps = np.diff(onsets)
    return {
        "candidate_gap_count": int(np.sum(gaps >= min_gap_sec)),
        "max_gap_sec": float(np.max(gaps)),
        "has_candidate_windows": bool(np.any(gaps >= min_gap_sec)),
    }


def estimate_pvt_reaction_time_feasibility(
    has_participant_rt: bool,
    labels: str | Iterable[str],
) -> str:
    """Return a conservative PVT RT feasibility status."""

    candidates = infer_ds007605_pvt_candidates(labels)
    if has_participant_rt and candidates["pvt_trials"] == "supported":
        return "partly_supported"
    if has_participant_rt:
        return "unclear_until_review"
    return "unsupported"


def audit_event_labels(
    *,
    dataset: str,
    subject_id: str,
    task: str,
    run: str,
    observed_labels: str | Iterable[str],
    has_participant_rt: bool = False,
    intertrial_gap_info: dict[str, float | int | bool] | None = None,
) -> pd.DataFrame:
    """Build event/condition feasibility rows for one raw pilot file."""

    observed_text = (
        ";".join(observed_labels)
        if not isinstance(observed_labels, str)
        else observed_labels
    )
    rows = []
    if dataset == "ds007823":
        candidates = infer_ds007823_condition_candidates(observed_text)
        for component, status in candidates.items():
            rows.append(
                {
                    "dataset": dataset,
                    "subject_id": subject_id,
                    "run": run,
                    "task": task,
                    "condition_or_component": component,
                    "observed_labels": observed_text,
                    "support_status": status,
                    "evidence": "raw annotations/events",
                    "human_review_required": status != "supported",
                    "notes": "Technical condition detection only; no clinical interpretation.",
                }
            )
    elif dataset == "ds007605":
        candidates = infer_ds007605_pvt_candidates(observed_text, task)
        for component, status in candidates.items():
            rows.append(
                {
                    "dataset": dataset,
                    "subject_id": subject_id,
                    "run": run,
                    "task": task,
                    "condition_or_component": component,
                    "observed_labels": observed_text,
                    "support_status": status,
                    "evidence": "raw annotations/events",
                    "human_review_required": status != "supported",
                    "notes": "PVT semantics remain pending human review.",
                }
            )
        rt_status = estimate_pvt_reaction_time_feasibility(has_participant_rt, observed_text)
        gap_info = intertrial_gap_info or {}
        rows.append(
            {
                "dataset": dataset,
                "subject_id": subject_id,
                "run": run,
                "task": task,
                "condition_or_component": "pvt_reaction_time",
                "observed_labels": observed_text,
                "support_status": rt_status,
                "evidence": "participants.tsv and raw annotations/events",
                "human_review_required": True,
                "notes": "Subject-level RT is available, but trial-level meaning is not finalized.",
            }
        )
        rows.append(
            {
                "dataset": dataset,
                "subject_id": subject_id,
                "run": run,
                "task": task,
                "condition_or_component": "baseline_or_intertrial_windows",
                "observed_labels": observed_text,
                "support_status": "partly_supported"
                if gap_info.get("has_candidate_windows")
                else "unclear_until_more_raw",
                "evidence": f"max_gap_sec={gap_info.get('max_gap_sec', 0)}",
                "human_review_required": True,
                "notes": "Candidate windows are technical timing candidates only.",
            }
        )
    return pd.DataFrame(rows)
