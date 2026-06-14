# Phase 3A ds007823 Human Review Packet

## Group and phenotype semantics

- Observed `group_original` counts in expanded pilot: {'Control': 16, 'Covid': 16}
- Source column: `group` from participants metadata.
- Phase 3A used group labels only as sampling/QC strata.
- Review COVID_symptoms, COVID_severity, Days_in_hospital, and phenotype fields.

## Condition semantics

| condition | support_status | n |
| --- | --- | --- |
| eyes_closed | partly_supported | 4 |
| eyes_closed | supported | 28 |
| eyes_open | partly_supported | 2 |
| eyes_open | supported | 30 |
| recovery | human_review_required | 10 |
| recovery | partly_supported | 3 |
| recovery | unsupported | 19 |

- Confirm eyes_closed and eyes_open labels.
- Recovery remains deferred unless reviewed.

## Channel and region mapping

- ds007823 pilot files loaded with the same compact EEG channel set.
- Review whether region definitions are acceptable for Phase 3B.

## Phase 3B readiness

| component | phase3b_status | evidence | blockers | recommended_phase3b_action | notes |
| --- | --- | --- | --- | --- | --- |
| raw download targeting | ready_for_phase3b | selected_files_loaded=32 |  | scale exact-file targeting | Technical readiness only; no scientific EEG finding. |
| raw reading | ready_for_phase3b | loaded=32/32 |  | scale if full-cohort dry-run remains safe | Technical readiness only; no scientific EEG finding. |
| channel metadata | conditional_ready | 21 EEG channels in loaded files | Human region review remains useful. | use ds007823 channel set | Technical readiness only; no scientific EEG finding. |
| condition segmentation: eyes_closed | needs_human_review | supported=28/32 |  | review/defer | Technical readiness only; no scientific EEG finding. |
| condition segmentation: eyes_open | needs_human_review | supported=30/32 |  | review/defer | Technical readiness only; no scientific EEG finding. |
| condition segmentation: recovery | defer | supported=0/32 | Recovery is deferred unless reviewed. | review/defer | Technical readiness only; no scientific EEG finding. |
| preprocessing threshold | ready_for_phase3b | passing_qc_rows=53 |  | keep 150 uV unless review changes protocol | Technical readiness only; no scientific EEG finding. |
| clean-data retention | ready_for_phase3b | passing_qc_rows=53 |  | scale with QC monitoring | Technical readiness only; no scientific EEG finding. |
| bad-channel detection | conditional_ready | simple robust detector implemented | Montage review remains pending. | use as QC flag | Technical readiness only; no scientific EEG finding. |
| epoch rejection | ready_for_phase3b | passing_qc_rows=53 |  | scale with attrition audit | Technical readiness only; no scientific EEG finding. |
| PSD computation | conditional_ready | computed_feature_rows=6900 | Aperiodic is proxy/readiness, not final model. | scale as technical feature extraction | Technical readiness only; no scientific EEG finding. |
| bandpower features | conditional_ready | computed_feature_rows=6900 | Aperiodic is proxy/readiness, not final model. | scale as technical feature extraction | Technical readiness only; no scientific EEG finding. |
| posterior alpha | conditional_ready | computed_feature_rows=6900 | Aperiodic is proxy/readiness, not final model. | scale as technical feature extraction | Technical readiness only; no scientific EEG finding. |
| individual alpha frequency | conditional_ready | computed_feature_rows=6900 | Aperiodic is proxy/readiness, not final model. | scale as technical feature extraction | Technical readiness only; no scientific EEG finding. |
| aperiodic fitting | conditional_ready | computed_feature_rows=6900 | Aperiodic is proxy/readiness, not final model. | scale as technical feature extraction | Technical readiness only; no scientific EEG finding. |
| QC bias/attrition | conditional_ready | bias_rows=6 | Technical audit only. | review before inference | Technical readiness only; no scientific EEG finding. |
| group semantics | needs_human_review | group_original used only as stratum | Clinical meaning unresolved. | review before modeling | Technical readiness only; no scientific EEG finding. |
| symptom/severity metadata | needs_human_review | COVID_symptoms/COVID_severity available | Semantics and missingness unresolved. | review before modeling | Technical readiness only; no scientific EEG finding. |
| full-cohort scaling | conditional_ready | expanded pilot completed | Requires full-cohort dry-run and human semantic review. | proceed after review | Technical readiness only; no scientific EEG finding. |
| ds007605 status | defer | Phase 2 retained zero ds007605 epochs | Needs QC/unit patch. | do not scale in Phase 3B | Technical readiness only; no scientific EEG finding. |
| cross-dataset status | defer | condition/channel comparability unresolved | Human review required. | defer convergence | Technical readiness only; no scientific EEG finding. |
