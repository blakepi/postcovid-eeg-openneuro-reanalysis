# Phase 4B/5 ds007823 Modeling Readiness Recommendation

Recommendation: keep inferential modeling locked. Proceed only to a separate human modeling-approval gate using the Phase 4A human review packet and readiness matrix.

No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced.

Even when a component is marked `ready_for_human_modeling_approval`, that does not unlock modeling automatically.

| component | status | evidence | blockers | recommended_next_action | notes |
| --- | --- | --- | --- | --- | --- |
| semantic lock | ready_for_human_modeling_approval | human_approved; hash=3e4de9849490d17a | modeling still requires new human approval | review Phase 4A packet before unlocking any inference | No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced. |
| group mapping | ready_for_human_modeling_approval | Control -> control; Covid -> covid | biological group interpretation remains locked | approve only inside a later modeling gate | QC labels only in Phase 4A. |
| sex metadata | ready_for_human_modeling_approval | participants columns=['participant_id', 'sex', 'group', 'COVID_symptoms', 'COVID_severity', 'Days_in_hospital'] | none for QC readiness | review as future covariate metadata | No sex-effect inference run. |
| COVID symptom metadata | conditional_ready_needs_review | COVID_symptoms present in participants.tsv | semantics/covariate role not approved | human covariate review before modeling | Descriptive carry-forward only. |
| COVID severity metadata | conditional_ready_needs_review | COVID_severity present in participants.tsv | severity modeling disabled | human covariate review before modeling | Descriptive carry-forward only. |
| days in hospital | conditional_ready_needs_review | Days_in_hospital present with missingness | covariate modeling disabled | review missingness and interpretation | No modeling in Phase 4A. |
| neurological assessment file | conditional_ready_needs_review | rows=169; columns=67 | symptom/severity modeling disabled | separate human covariate phase | Descriptive metadata only. |
| raw download completeness | ready_for_human_modeling_approval | | check_name | status | evidence | notes |
| --- | --- | --- | --- |
| dataset_only_ds007823 | pass | ds007823 | Phase 4A must not include ds007605 rows. |
| subject_count | pass | 169 | Expected 169 primary raw subjects. |
| primary_raw_file_count | pass | 169 | Expected 169 primary raw EDF/raw-like files. |
| raw_like_file_count | pass | 169 | Expected 169 raw-like files. |
| no_ds007605_paths | pass | 0 | No ds007605 path strings are allowed in Phase 4A inputs. |
| total_manifest_size_gb | pass | 1.075 | Expected approximately 1.075 GB from Phase 3B. |
| primary_raw_files_under_approved_path | review | 0/169 | Primary raw files should remain under data/raw/ds007823. |
| raw_files_git_ignored | pass | ?? data/interim/
?? data/processed/
?? data/raw/
!! data/raw/ds007823/ | Raw files must remain ignored by git and not copied into docs/results. | | none identified for ds007823 QC | retain raw ignore checks | No raw files copied into docs/results. |
| raw reading completeness | ready_for_human_modeling_approval | | check_name | status | evidence | notes |
| --- | --- | --- | --- |
| rows | pass | 169 | Expected 169 raw reading rows. |
| loaded | pass | 169 | All primary raw files should load. |
| failed_loads | pass | 0 | Failed loads require review. |
| sampling_frequency | pass | [200.0] | Expected 200 Hz. |
| eeg_channel_counts | pass | [21, 22] | Expected 21 or 22 EEG channels. |
| duration_range_sec | pass | 282.0 to 1200.0 | Duration plausibility check only. | | none identified | carry raw audit into modeling review | 169/169 loaded if validation passed. |
| channel count consistency | conditional_ready_needs_review | EEG channel counts observed as 21 or 22 | minor channel-count variation | review channel/region coverage before modeling | Technical readiness only. |
| eyes-closed segmentation | ready_for_human_modeling_approval | eyes_closed attrition table produced | some rows fail duration/QC | consider eyes-closed as primary only after human modeling approval | No effects tested. |
| eyes-open segmentation | conditional_ready_needs_review | eyes_open attrition table produced | low QC pass count relative to eyes_closed | review as secondary/exploratory or exclude from first modeling gate | No effects tested. |
| recovery deferred | defer | semantic lock recovery approved=false | no human-approved recovery semantics | keep deferred | Recovery not extracted. |
| clean-time accounting | ready_for_human_modeling_approval | all_invariants_pass=True | none if all pass | use effective_clean_data_seconds as official metric | Naive retained seconds is audit-only. |
| QC pass rate | conditional_ready_needs_review | ready_subject_condition_rows=194; total_rows=338 | eyes_open attrition and non-ready rows | human QC threshold decision before modeling | These summaries are technical QC attrition checks only. They are not biological group comparisons and must not be interpreted as disease effects. |
| problematic subject-condition rows | conditional_ready_needs_review | {'ready_for_later_modeling_review': 194, 'insufficient_clean_data': 78, 'too_many_rejected_epochs': 39, 'insufficient_condition_duration': 20, 'missing_approved_label': 3, 'not_ready': 2, 'preprocessing_failed': 2} | non-ready rows require exclusion/special handling | review problematic rows table | Technical exclusions only. |
| absolute_log_bandpower | ready_for_human_modeling_approval | feature-readiness rows=84 | modeling remains locked | consider in a later human-approved modeling phase | No group comparison performed. |
| relative_bandpower | ready_for_human_modeling_approval | feature-readiness rows=84 | modeling remains locked | consider in a later human-approved modeling phase | No group comparison performed. |
| spectral_ratio | ready_for_human_modeling_approval | feature-readiness rows=42 | modeling remains locked | consider in a later human-approved modeling phase | No group comparison performed. |
| individual_alpha_frequency | ready_for_human_modeling_approval | feature-readiness rows=6 | modeling remains locked | consider in a later human-approved modeling phase | No group comparison performed. |
| aperiodic proxy | defer | classified proxy_only_do_not_model_yet | final specparam not implemented/approved | implement final specparam before modeling | Proxy values are readiness-only. |
| region coverage | ready_for_human_modeling_approval | global/frontal/central/temporal/parietal/occipital/posterior present | channel-count variation needs review | review region coverage table | No feature values compared by group. |
| feature duplicate status | ready_for_human_modeling_approval | duplicate rows=0 | duplicates require review if nonzero | resolve before modeling if any duplicates exist | Duplicates not silently removed. |
| feature missingness | ready_for_human_modeling_approval | missingness table produced; generated rows have no missing values if counts are zero | subject-condition attrition still drives availability | review feature missingness table | No group-effect missingness test. |
| eyes-closed primary spectral analysis | ready_for_human_modeling_approval | technical readiness is strongest for eyes_closed | requires separate modeling unlock | human approval gate before inference | No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced. |
| eyes-open secondary spectral analysis | conditional_ready_needs_review | eyes_open has lower pass count | attrition and clean-time limitations | human decision: secondary, sensitivity, or exclude | No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced. |
| within-condition QC-adjusted models | conditional_ready_needs_review | QC covariates available | statistical modeling locked | predefine model covariates in later phase | No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced. |
| sensitivity with stricter clean-time threshold | conditional_ready_needs_review | effective_clean_data_seconds available | threshold choice needs human approval | predefine sensitivity threshold before modeling | No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced. |
| sensitivity excluding partial/ambiguous rows | conditional_ready_needs_review | readiness and problematic rows available | exclusion rules need approval | review problematic subject-condition table | No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced. |
| aperiodic final specparam implementation before modeling | needs_code_fix | current output is proxy-only | final specparam output absent | implement and validate specparam in a later phase | Do not model proxy aperiodic rows. |
| symptom/severity covariate modeling | defer | metadata present but permissions disabled | covariate semantics not approved | separate human covariate approval phase | No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced. |
| analytic readiness allowed_for_inference_now | ready_for_human_modeling_approval | all allowed_for_inference_now false=True | modeling remains locked | keep false until explicit human unlock | No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced. |
