# One-Shot ds007605 Rescue Plan

## Scope
The ds007605 rescue is bounded to pilot feasibility, amplitude-unit sanity, epoch-retention diagnostics, and semantic comparability review. It does not run full ds007605 inference unless all success criteria are met.
## Input audit
| path | exists | status |
| --- | --- | --- |
| docs/phase_2_completion_report.md | True | pass |
| docs/phase_2_human_review_packet.md | True | pass |
| results/tables/phase2_raw_reading_audit.csv | True | pass |
| results/tables/phase2_event_condition_audit.csv | True | pass |
| results/tables/phase2_channel_mapping_audit.csv | True | pass |
| results/tables/phase2_pilot_qc_metrics.csv | True | pass |
| results/tables/phase2_feature_smoke_test.csv | True | pass |
| results/tables/ds007605_harmonized_metadata_preliminary.csv | True | pass |
| results/tables/ds007605_candidate_columns.csv | True | pass |
| data/metadata/ds007605/participants.tsv | True | pass |
| data/metadata/ds007605/participants.json | True | pass |
## Decision criteria
| criterion | passed | evidence |
| --- | --- | --- |
| raw_load_success | False | loaded_subjects=0 |
| eeg_units_plausible | False | microvolt distribution checked from pilot raw files |
| epoch_retention_nonzero | False | subjects_with_nonzero_retention=0 |
| condition_or_pvt_window_defensible | True | PVT context exists but is not resting-state comparable |
| group_or_symptom_semantics_defensible | True | metadata group/fatigue/PVT fields require separate semantic review |
| full_ds007605_analysis_ready | False | Pilot rescue produced technical information, but ds007605 remains PVT-context/pilot-only and not comparable to ds007823 resting eyes-closed inference in this run. |
