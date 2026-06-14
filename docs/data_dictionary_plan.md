# Data Dictionary Plan

## Goal

Create verified, dataset-specific and harmonized data dictionaries before any raw EEG preprocessing or statistical modeling. No participant-level variable should be used until it has been checked against local metadata files.

## Dataset-Specific Dictionary Fields

| Field | Description |
| --- | --- |
| dataset | OpenNeuro accession |
| source_file | Relative metadata file path |
| column | Original column name |
| sidecar_description | Description from JSON sidecar, if available |
| observed_dtype | Observed pandas dtype |
| n_rows | Number of rows |
| n_missing | Missing values |
| pct_missing | Percent missing |
| values_or_range | Categorical values or numeric range |
| planned_role | covariate, grouping, symptom, QC, event, or unused |
| harmonized_target | Candidate harmonized variable |
| decision | accepted, rejected, requires review, missing |
| notes | Ambiguity and audit notes |

## Harmonized Candidate Variables

| Canonical variable | ds007823 source | ds007605 source | Status |
| --- | --- | --- | --- |
| subject_id | participant_id | participant_id | required |
| age | to be verified | to be verified | planned covariate |
| sex | to be verified | to be verified | planned covariate |
| group_original | to be verified | to be verified | planned grouping candidate |
| group_harmonized | not assigned in Phase 0 | not assigned in Phase 0 | requires manual review |
| covid_status | to be verified | to be verified | planned |
| post_covid_status | to be verified | to be verified | planned |
| cognitive_symptom_group | to be verified | to be verified | planned |
| fatigue_score | to be verified | to be verified | planned |
| facit_fatigue | to be verified | to be verified | planned if present |
| hads_anxiety | to be verified | to be verified | planned if present |
| hads_depression | to be verified | to be verified | planned if present |
| psqi | to be verified | to be verified | planned if present |
| pvt_available | not assumed | to be verified | ds007605-specific candidate |

## Audit Rules

Empty candidate mappings are allowed in Phase 0 and mean "not verified yet." Missing required fields must fail clearly. Optional fields must be recorded in an audit table when absent. Group labels must not be hard-coded without inspecting local metadata.

## Phase 1 Verification Status

| Dataset | Variable | Source file | Source column | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| ds007823 | subject_id | participants.tsv | participant_id | verified_available | 169 rows, no duplicate IDs. |
| ds007823 | sex | participants.tsv | sex | verified_available | Values observed: F, M. |
| ds007823 | age | participants.tsv | none found | verified_absent | Age was not found in acquired participant metadata. |
| ds007823 | group_original | participants.tsv | group | candidate_found_requires_review | Values observed: Covid, Control. No harmonized recoding performed. |
| ds007823 | COVID symptoms/severity | participants.tsv | COVID_symptoms, COVID_severity | candidate_found_requires_review | Missing for control rows; semantics require review. |
| ds007823 | neurological symptoms/fatigue | phenotype/neurological_assesment.tsv | multiple columns including Fatigue | candidate_found_requires_review | Phenotype table available; mappings require human review. |
| ds007823 | eyes closed/open | *_events.tsv | trial_type | verified_available | `eyes_closed` and `eyes_open` labels appear in event files. |
| ds007605 | subject_id | participants.tsv | participant_id | verified_available | 98 rows, no duplicate IDs. |
| ds007605 | age | participants.tsv | age | verified_available | Candidate covariate available. |
| ds007605 | sex | participants.tsv | sex | verified_available | Values observed: F, M. |
| ds007605 | group_original | participants.tsv | group | candidate_found_requires_review | Values observed: withPCS, withoutPCS. Semantics require review. |
| ds007605 | fatigue | participants.tsv | facit_f_FS, group_Fatigue | candidate_found_requires_review | FACIT-like and fatigue-group candidates found. |
| ds007605 | HADS | participants.tsv | hads_a_total_score, hads_d_total_score | verified_available | Candidate anxiety/depression covariates available. |
| ds007605 | PSQI | participants.tsv | psqi_total_score | verified_available | Candidate sleep covariate available. |
| ds007605 | PVT behavior | participants.tsv | pvt_reaction_time | verified_available | Participant-level PVT reaction-time summary found. |
| ds007605 | PVT events | *_events.tsv | onset, duration, sample, type, value | verified_available | PVT task event files available. |
| ds007605 | resting state | task/run metadata | none found | verified_absent | Downloaded metadata show task `pvt`, not explicit rest. |

## Phase 2 Raw Pilot Verification Status

| Dataset | Variable or component | Source | Status | Notes |
| --- | --- | --- | --- | --- |
| ds007823 | raw reading | pilot EDF files | supported_by_raw_pilot | Four selected pilot files loaded at 200 Hz. |
| ds007823 | eyes closed/open | raw annotations/events | supported_by_raw_pilot | Raw pilot supports technical segmentation feasibility. |
| ds007823 | pilot PSD/bandpower smoke test | conservative pilot epochs | supported_by_raw_pilot | Four smoke-test feature rows computed without group statistics. |
| ds007605 | raw reading | pilot BrainVision files | supported_by_raw_pilot | Four selected pilot files loaded with 128 EEG channels. |
| ds007605 | PVT events | raw annotations/events | supported_by_raw_pilot | Trial/event feasibility is present, but PVT definitions need review. |
| ds007605 | pilot QC retention | conservative pilot epochs | unsupported_by_raw_pilot | Current conservative amplitude rejection retained zero epochs. |
| ds007605 | pilot PSD/bandpower smoke test | conservative pilot epochs | unsupported_by_raw_pilot | Feature rows failed because no epochs survived conservative rejection. |
| cross_dataset | common-channel convergence | raw channel audit | candidate_found_requires_review | ds007605 needs montage/alias or region mapping review. |

## Phase 3A Planned ds007823 Verification Targets

| Dataset | Variable or component | Source | Status | Notes |
| --- | --- | --- | --- | --- |
| ds007823 | expanded-pilot raw reading | selected EDF files | not_yet_checked | Phase 3A writes raw reading audit after selected-subject download. |
| ds007823 | eyes-closed/open segmentation | raw annotations | not_yet_checked | Phase 3A hardens duration and label checks. |
| ds007823 | recovery | raw annotations | candidate_found_requires_review | Recovery remains deferred unless labels are consistent and reviewed. |
| ds007823 | QC retention | condition epochs | not_yet_checked | Phase 3A tests 100/150/200/300 uV thresholds. |
| ds007823 | feature readiness | condition epochs | not_yet_checked | Phase 3A writes non-inferential feature-readiness rows only. |

## Phase 3A ds007823 Completion Status

| Dataset | Variable or component | Source | Status | Notes |
| --- | --- | --- | --- | --- |
| ds007823 | expanded-pilot raw reading | selected EDF files | supported_by_raw_pilot | 32/32 selected files loaded. |
| ds007823 | eyes-closed segmentation | event-marker intervals | candidate_found_requires_review | Supported in 28/32 files under configured duration threshold. |
| ds007823 | eyes-open segmentation | event-marker intervals | candidate_found_requires_review | Supported in 30/32 files under configured duration threshold. |
| ds007823 | recovery | event-marker intervals | candidate_found_requires_review | Mixed support; deferred pending human review. |
| ds007823 | QC retention at 150 uV | condition epochs | supported_by_raw_pilot | 29/32 eyes-closed rows and 24/32 eyes-open rows passed QC. |
| ds007823 | feature readiness | condition epochs | supported_by_raw_pilot | 6,900 feature rows computed; 4 readiness rows failed due no retained epochs. |

## Phase 3B ds007823 Semantic-Lock Status

| Dataset | Variable or component | Source | Status | Notes |
| --- | --- | --- | --- | --- |
| ds007823 | group_original | config/ds007823_semantic_lock.yaml | candidate_found_requires_review | Control/Covid mapping is present for provenance but remains pending human review before biological interpretation. |
| ds007823 | eyes_closed labels | config/ds007823_semantic_lock.yaml | candidate_found_requires_review | Full-cohort extraction is blocked until approved labels are encoded. |
| ds007823 | eyes_open labels | config/ds007823_semantic_lock.yaml | candidate_found_requires_review | Full-cohort extraction is blocked until approved labels are encoded. |
| ds007823 | recovery labels | config/ds007823_semantic_lock.yaml | not_applicable | Recovery remains deferred unless explicitly approved. |
| ds007823 | effective_clean_data_seconds | src/postcovid_eeg/clean_time.py | supported_by_full_raw_processing | Corrected accounting utility added; full-cohort values are not available until semantic approval permits processing. |

## Phase 4A ds007823 QC/Readiness Dictionary Addendum

| Dataset | Variable or component | Source | Status | Notes |
| --- | --- | --- | --- | --- |
| ds007823 | semantic lock | config/ds007823_semantic_lock.yaml | human_approved | Phase 4A verifies approval and keeps inference disabled. |
| ds007823 | subject-condition readiness | results/tables/phase4a_ds007823_subject_condition_readiness.csv | generated_by_phase4a | One row per subject-condition with QC status, clean-time metrics, and readiness reason. |
| ds007823 | analytic readiness | results/tables/phase4a_ds007823_analytic_readiness_table.csv | generated_by_phase4a | Feature-level technical readiness table; `allowed_for_inference_now` is false for all rows. |
| ds007823 | aperiodic proxy | results/tables/phase4a_ds007823_feature_readiness.csv | proxy_only | Readiness-only proxy; not final specparam and not eligible for modeling without later replacement/approval. |
| ds007605 | all Phase 4A components | none | deferred | Phase 4A does not process or inspect ds007605 raw files. |

## Phase 4B ds007823 Analysis-Set Freeze Addendum

| Dataset | Variable or component | Source | Status | Notes |
| --- | --- | --- | --- | --- |
| ds007823 | modeling lock | config/ds007823_modeling_lock.yaml | pending_human_modeling_approval | Inference, p-values, group effect sizes, classifiers, ds007605, and cross-dataset work remain disabled. |
| ds007823 | statistical analysis plan | config/ds007823_statistical_analysis_plan.yaml | draft_pending_human_approval | Model formulas are stored as design-only templates for later review. |
| ds007823 | model candidate feature table | results/tables/phase4b_ds007823_model_candidate_features_long.csv | frozen_candidate_table | Contains computed non-proxy feature rows only; `allowed_for_inference_now` remains false. |
| ds007823 | aperiodic proxy rows | results/tables/phase4b_ds007823_aperiodic_proxy_deferred_rows.csv | deferred | Proxy-only outputs are not final specparam outputs. |
| ds007823 | age | participants.tsv | unavailable | Age is not included unless separately verified. |
| ds007605 | all Phase 4B components | none | deferred | Not processed in Phase 4B. |

## Phase 5A ds007823 Modeling-Lock Addendum

| Dataset | Variable or component | Source | Status | Notes |
| --- | --- | --- | --- | --- |
| ds007823 | Phase 5A inference config | config/ds007823_phase5a_inference.yaml | prepared_blocked_by_lock | Defines the small approved first-pass scope that may be used only after manual modeling approval. |
| ds007823 | modeling-lock validation | results/tables/phase5a_ds007823_modeling_lock_validation.csv | generated_by_phase5a_validation | Records whether semantic/modeling locks permit inference. Pending approval blocks downstream commands. |
| ds007823 | blocked report | docs/phase_5a_ds007823_blocked_report.md | generated_when_lock_pending | Documents that no inference was run because the modeling lock remains pending. |
| ds007823 | Phase 5A analysis dataset | results/tables/phase5a_ds007823_analysis_dataset.csv | not_generated_while_blocked | Must not be generated until lock validation passes. |
| ds007823 | p-values/effect sizes/confidence intervals | results/tables/phase5a_ds007823_model_results.csv | not_generated_while_blocked | Must not be generated until lock validation passes. |
| ds007605 | all Phase 5A components | none | deferred | Not processed in Phase 5A. |

## Phase 5A ds007823 Postapproval Output Addendum

| Dataset | Variable or component | Source | Status | Notes |
| --- | --- | --- | --- | --- |
| ds007823 | Phase 5A analysis dataset, long | results/tables/phase5a_ds007823_analysis_dataset_long.csv | generated_by_phase5a_postapproval | One row per subject-condition-feature-region approved for modeling. |
| ds007823 | Phase 5A analysis dataset, wide | results/tables/phase5a_ds007823_analysis_dataset_wide.csv | generated_by_phase5a_postapproval | One row per subject-condition with feature columns for audit and sensitivity context. |
| ds007823 | condition_role | Phase 5A config | generated_by_phase5a_postapproval | `eyes_closed` is primary; `eyes_open` is secondary/exploratory. |
| ds007823 | feature_scope | Phase 5A config and feature rules | generated_by_phase5a_postapproval | Labels primary families and secondary/exploratory classical bandpower or spectral-ratio rows. |
| ds007823 | model results | results/tables/phase5a_ds007823_model_results.csv | generated_by_phase5a_postapproval | OLS/HC3 group-association outputs; not causal or diagnostic claims. |
| ds007823 | FDR results | results/tables/phase5a_ds007823_fdr_results.csv | generated_by_phase5a_postapproval | BH FDR within condition, feature family, and model tier. |
| ds007823 | model diagnostics and failures | results/tables/phase5a_ds007823_model_diagnostics.csv; results/tables/phase5a_ds007823_model_failures.csv | generated_by_phase5a_postapproval | Documents model diagnostics, skipped tiers, and failures. |
| ds007605 | all Phase 5A components | none | deferred | Not processed in Phase 5A. |

## Phase 5B ds007823 Statistical Review Addendum

| Dataset | Variable or component | Source | Status | Notes |
| --- | --- | --- | --- | --- |
| ds007823 | Phase 5B input validation | results/tables/phase5b_ds007823_input_validation.csv | generated_by_phase5b | Confirms Phase 5A files exist and forbidden rows are absent. |
| ds007823 | diagnostic flags | results/tables/phase5b_ds007823_diagnostic_summary.csv | generated_by_phase5b | Summarizes condition number, residual, Cook's-distance, sample-size, and warning flags. |
| ds007823 | result review table | results/tables/phase5b_ds007823_result_review_table.csv | generated_by_phase5b | Joins Phase 5A results with diagnostic review flags. |
| ds007823 | sensitivity results | results/tables/phase5b_ds007823_sensitivity_results.csv | generated_by_phase5b | Review-only tier concordance, influence, and clean-time sensitivity outputs. |
| ds007823 | robustness classification | results/tables/phase5b_ds007823_robustness_classification.csv | generated_by_phase5b | Conservative robustness classes; nominal-only rows are not positive findings. |
| ds007823 | interpretation readiness | results/tables/phase5b_ds007823_interpretation_readiness.csv | generated_by_phase5b | Aggregated readiness categories for human review. |
| ds007605 | all Phase 5B components | none | deferred | Not processed in Phase 5B. |
