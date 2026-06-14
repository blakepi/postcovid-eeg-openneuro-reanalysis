# One-Shot ds007605 Deferred Report

## Outcome
ds007605 is deferred from inferential and cross-dataset analysis in this one-shot run.
## Rationale
| criterion | passed | evidence |
| --- | --- | --- |
| raw_load_success | False | loaded_subjects=0 |
| eeg_units_plausible | False | microvolt distribution checked from pilot raw files |
| epoch_retention_nonzero | False | subjects_with_nonzero_retention=0 |
| condition_or_pvt_window_defensible | True | PVT context exists but is not resting-state comparable |
| group_or_symptom_semantics_defensible | True | metadata group/fatigue/PVT fields require separate semantic review |
| full_ds007605_analysis_ready | False | Pilot rescue produced technical information, but ds007605 remains PVT-context/pilot-only and not comparable to ds007823 resting eyes-closed inference in this run. |
The available evidence supports treating ds007605 as a PVT-context feasibility dataset requiring separate preprocessing and semantic review, not as a directly comparable resting eyes-closed validation dataset for ds007823.
