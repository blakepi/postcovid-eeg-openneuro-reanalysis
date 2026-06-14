# Phase 4A ds007823 Human Review Packet

No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced.

## Semantic lock status

- Lock status: `human_approved`
- Current hash: `3e4de9849490d17a`
- Group mapping approved: `Control -> control`, `Covid -> covid`.
- Eyes-closed/open approved: exact labels `eyes_closed` and `eyes_open`.
- Recovery deferred.
- Inference disabled.

## Full-cohort data completeness

- Raw files loaded/failed summary: | check_name | status | evidence | notes |
| --- | --- | --- | --- |
| rows | pass | 169 | Expected 169 raw reading rows. |
| loaded | pass | 169 | All primary raw files should load. |
| failed_loads | pass | 0 | Failed loads require review. |
| sampling_frequency | pass | [200.0] | Expected 200 Hz. |
| eeg_channel_counts | pass | [21, 22] | Expected 21 or 22 EEG channels. |
| duration_range_sec | pass | 282.0 to 1200.0 | Duration plausibility check only. |
- Duration range: 282.0 to 1200.0
- Channel counts expected from Phase 3B audit: 21 or 22 EEG channels.

## Condition attrition

| condition | expected_subject_condition_rows | rows | supported_rows | insufficient_condition_duration | missing_approved_label | preprocessing_failed | insufficient_clean_data | too_many_rejected_epochs | too_many_bad_channels | pass | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eyes_closed | 169 | 169 | 157 | 10 | 1 | 1 | 0 | 8 | 1 | 148 | technical QC audit only, not biological inference |
| eyes_open | 169 | 169 | 156 | 10 | 2 | 1 | 78 | 31 | 1 | 46 | technical QC audit only, not biological inference |
Recovery remains deferred.

## QC readiness

- Official clean-time metric: `effective_clean_data_seconds`.
- Clean-time invariant pass count: 338/338.
- Subject-condition readiness counts: `{'ready_for_later_modeling_review': 194, 'insufficient_clean_data': 78, 'too_many_rejected_epochs': 39, 'insufficient_condition_duration': 20, 'missing_approved_label': 3, 'not_ready': 2, 'preprocessing_failed': 2}`
- Problematic rows needing review: 144

## Feature readiness

- Feature inventory rows: 230
- Feature schema audit rows: 23
- Feature missingness rows: 230
- Duplicate audit rows: 0
- Aperiodic proxy warning: proxy/readiness-only, not final specparam output.

## Technical attrition by group/sex

These summaries are technical QC attrition checks only. They are not biological group comparisons and must not be interpreted as disease effects.

| group_original | qc_status | rows | subjects | median_effective_clean_data_seconds | median_rejected_epoch_fraction | notes |
| --- | --- | --- | --- | --- | --- | --- |
| Control | insufficient_clean_data | 39 | 39 | 50.0 | 0.28 | technical_qc_audit_only_not_biological_inference |
| Control | insufficient_condition_duration | 12 | 12 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| Control | missing_approved_label | 2 | 1 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| Control | pass | 96 | 74 | 253.0 | 0.0387091943695716 | technical_qc_audit_only_not_biological_inference |
| Control | preprocessing_failed | 2 | 1 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| Control | too_many_rejected_epochs | 15 | 11 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| Covid | insufficient_clean_data | 39 | 39 | 50.0 | 0.2666666666666666 | technical_qc_audit_only_not_biological_inference |
| Covid | insufficient_condition_duration | 8 | 8 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| Covid | missing_approved_label | 1 | 1 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| Covid | pass | 98 | 78 | 206.00000000000009 | 0.0597147950089126 | technical_qc_audit_only_not_biological_inference |
| Covid | too_many_bad_channels | 2 | 1 | 80.0 | 0.276774193548387 | technical_qc_audit_only_not_biological_inference |
| Covid | too_many_rejected_epochs | 24 | 20 | 23.99999999999997 | 0.7453703703703703 | technical_qc_audit_only_not_biological_inference |

| sex | qc_status | rows | subjects | median_effective_clean_data_seconds | median_rejected_epoch_fraction | notes |
| --- | --- | --- | --- | --- | --- | --- |
| F | insufficient_clean_data | 50 | 50 | 50.0 | 0.2834821428571428 | technical_qc_audit_only_not_biological_inference |
| F | insufficient_condition_duration | 13 | 13 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| F | pass | 112 | 91 | 220.0 | 0.0557715485401033 | technical_qc_audit_only_not_biological_inference |
| F | preprocessing_failed | 2 | 1 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| F | too_many_bad_channels | 2 | 1 | 80.0 | 0.276774193548387 | technical_qc_audit_only_not_biological_inference |
| F | too_many_rejected_epochs | 29 | 23 | 16.0 | 0.8095238095238095 | technical_qc_audit_only_not_biological_inference |
| M | insufficient_clean_data | 28 | 28 | 50.0 | 0.2357142857142856 | technical_qc_audit_only_not_biological_inference |
| M | insufficient_condition_duration | 7 | 7 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| M | missing_approved_label | 3 | 2 | 0.0 | 1.0 | technical_qc_audit_only_not_biological_inference |
| M | pass | 82 | 61 | 240.0 | 0.0385185185185185 | technical_qc_audit_only_not_biological_inference |
| M | too_many_rejected_epochs | 10 | 8 | 16.0 | 0.8541666666666667 | technical_qc_audit_only_not_biological_inference |

## Decisions needed before modeling

1. Should eyes-closed be the primary condition for first inferential modeling, given eyes-open attrition?
2. Should eyes-open be secondary, exploratory, or excluded from initial modeling?
3. What minimum `effective_clean_data_seconds` should be required for modeling?
4. Should subjects/conditions with `30-60` effective clean seconds be included in sensitivity only?
5. Should aperiodic proxy features be excluded until final specparam modeling is implemented?
6. Should group and sex QC imbalance be acceptable, or should matching/weighting be planned?
7. Should symptom/severity variables remain descriptive until a later covariate phase?
8. Is the analytic readiness table acceptable for a later modeling-unlock phase?
