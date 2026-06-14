# Phase 3B Completion Report

Status: blocked pending human-reviewed ds007823 semantic lock.

Phase 3B did not run full-cohort ds007823 raw download, preprocessing, or feature extraction. This is intentional: the Phase 3A packet and readiness recommendation require human approval before full processing.

## Semantic lock

| dataset | phase | status | approved_by | approval_date | semantic_lock_hash | eyes_closed_approved | eyes_closed_labels | eyes_open_approved | eyes_open_labels | recovery_approved | raw_download_allowed | preprocessing_allowed | feature_extraction_allowed | inferential_statistics_allowed | warnings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ds007823 | 3B | pending_human_review |  |  | aafb5dfdab2cea21 | False |  | False |  | False | False | False | False | False | eyes_closed is not approved for Phase 3B extraction.; eyes_open is not approved for Phase 3B extraction.; recovery is not approved for Phase 3B extraction. |

## Phase 3A evidence inspected

- Selected subjects: 32
- Group counts: {'Control': 16, 'Covid': 16}
- Sex counts: {'F': 16, 'M': 16}
- Raw loaded: 32/32
- Sampling rates: [200.0]
- EEG channel counts: [21, 22]
- Raw duration range: 690.0 to 912.0 sec

## Condition support from Phase 3A

| condition | support_status | n |
| --- | --- | --- |
| eyes_closed | partly_supported | 4 |
| eyes_closed | supported | 28 |
| eyes_open | partly_supported | 2 |
| eyes_open | supported | 30 |
| recovery | human_review_required | 10 |
| recovery | partly_supported | 3 |
| recovery | unsupported | 19 |

## Clean-seconds correction

A dedicated `effective_clean_data_seconds` utility was added. It merges overlapping retained epoch intervals and clips them to condition boundaries. The old overlapped epoch-count seconds are retained only as `retained_epoch_seconds_naive`.

| dataset | condition | phase3a_metric | phase3b_required_metric | median_phase3a_clean_seconds | max_phase3a_clean_seconds | max_condition_duration_sec | max_raw_duration_sec | phase3a_overlap_double_count_risk | phase3b_status | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ds007823 | eyes_closed | clean_data_seconds | effective_clean_data_seconds | 1068.6625 | 1430.21 | 751.2449999999999 | 912.0 | True | code_fix_added_pending_full_processing | Phase 3B must use unique retained time coverage, not epoch-count seconds. |
| ds007823 | eyes_open | clean_data_seconds | effective_clean_data_seconds | 77.9025 | 175.78 | 109.08000000000004 | 912.0 | True | code_fix_added_pending_full_processing | Phase 3B must use unique retained time coverage, not epoch-count seconds. |

## Phase 4 readiness

Do not proceed to Phase 4 until human review approves group and condition semantics and Phase 3B full-cohort QC/features have actually run.
