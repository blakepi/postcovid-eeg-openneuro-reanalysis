# Phase 1 Analysis Feasibility

Proceed to Phase 2: conditional.

Conditions: perform a small raw-data pilot only after human review of ds007823 phenotype/group semantics, ds007605 `group` semantics, and condition comparability across COVID-task and PVT-task contexts.

Phase 2 follow-up: the small raw-data pilot completed. ds007823 passed raw reading, QC, and feature smoke testing. ds007605 raw reading and PVT event validation passed, but current conservative QC retained zero epochs, so ds007605 requires a QC threshold/unit patch before scaling.

## Feasibility Matrix

| analysis_id | analysis_name | dataset | required_metadata | required_raw_data | metadata_status | raw_data_needed_later | support_status | phase_2_action | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 823_group | COVID/control or survivor/contact group comparison | ds007823 | group | EEG | group column found | True | supported_for_phase2 | raw pilot after label review | group values are Covid and Control; no recoding performed. |
| 823_ec | Eyes-closed resting EEG spectral features | ds007823 | eyes_closed events | EEG | eyes_closed labels found | True | supported_for_phase2 | pilot one or two subjects | Task label is COVID; condition labels support eyes-closed segmentation. |
| 823_eo | Eyes-open resting EEG spectral features | ds007823 | eyes_open events | EEG | eyes_open labels found | True | supported_for_phase2 | pilot one or two subjects | Task label is COVID; condition labels support eyes-open segmentation. |
| 823_eceo | Eyes-closed vs eyes-open comparison | ds007823 | eyes_closed and eyes_open events | EEG | both labels found | True | supported_for_phase2 | pilot segmentation | Requires raw timing verification. |
| 823_symptoms | Symptom/severity/time-since-infection covariate analysis | ds007823 | COVID_symptoms, COVID_severity, neurological assessment | EEG | candidate symptom columns found; age absent | True | partly_supported_needs_human_review | review phenotype dictionary | Age was not found in participants metadata. |
| 605_group | Cognitive symptom group comparison | ds007605 | group | EEG | group column found | True | partly_supported_needs_human_review | review group semantics | group values are withPCS/withoutPCS; cognitive meaning requires documentation review. |
| 605_fatigue | Fatigue score association | ds007605 | facit_f_FS | EEG | FACIT candidate found | True | supported_for_phase2 | raw PVT pilot | Missingness should be reviewed. |
| 605_facit | FACIT-Fatigue association | ds007605 | facit_f_FS | EEG | FACIT candidate found | True | supported_for_phase2 | raw PVT pilot | Column name facit_f_FS found. |
| 605_hads | HADS-adjusted analysis | ds007605 | hads_a_total_score, hads_d_total_score | EEG | HADS columns found | True | supported_for_phase2 | raw PVT pilot | Missingness should be reviewed. |
| 605_psqi | PSQI-adjusted analysis | ds007605 | psqi_total_score | EEG | PSQI column found | True | supported_for_phase2 | raw PVT pilot | Missingness should be reviewed. |
| 605_pvt_behavior | PVT behavioral summary extraction | ds007605 | pvt_reaction_time, events | none or events | participant PVT summary found | False | supported_for_phase2 | define PVT metrics | Trial-level metrics may require event parsing. |
| 605_pvt_eeg | PVT trial-level EEG feasibility | ds007605 | task-pvt events | EEG | PVT events found | True | supported_for_phase2 | pilot one or two subjects | Requires raw EEG timing verification. |
| 605_rest | Resting-state EEG spectral analysis | ds007605 | rest task | EEG | no rest task found | True | unsupported_from_metadata | do not plan rest analysis unless new metadata appears | Downloaded metadata shows task-pvt only. |
| 605_pvt_baseline | Baseline/inter-trial PVT-context EEG analysis | ds007605 | PVT events | EEG | events found | True | unclear_needs_raw_pilot | inspect raw timing | Intertrial windows require raw pilot. |
| cross_1 | Common-channel spectral feature extraction | cross_dataset | channel intersection, comparable conditions | EEG | channel metadata available; condition comparability requires review | True | defer | raw pilot after condition review | ds007823 condition context and ds007605 PVT context are not the same. |
| cross_2 | Frontal/central theta convergence | cross_dataset | channel intersection, comparable conditions | EEG | channel metadata available; condition comparability requires review | True | defer | raw pilot after condition review | ds007823 condition context and ds007605 PVT context are not the same. |
| cross_3 | Slowing-index convergence | cross_dataset | channel intersection, comparable conditions | EEG | channel metadata available; condition comparability requires review | True | defer | raw pilot after condition review | ds007823 condition context and ds007605 PVT context are not the same. |
| cross_4 | Posterior-alpha convergence | cross_dataset | channel intersection, comparable conditions | EEG | channel metadata available; condition comparability requires review | True | defer | raw pilot after condition review | ds007823 condition context and ds007605 PVT context are not the same. |
| cross_5 | Individual-alpha-frequency convergence | cross_dataset | channel intersection, comparable conditions | EEG | channel metadata available; condition comparability requires review | True | defer | raw pilot after condition review | ds007823 condition context and ds007605 PVT context are not the same. |
| cross_6 | Aperiodic-exponent convergence | cross_dataset | channel intersection, comparable conditions | EEG | channel metadata available; condition comparability requires review | True | defer | raw pilot after condition review | ds007823 condition context and ds007605 PVT context are not the same. |
| cross_7 | Connectivity secondary analysis feasibility | cross_dataset | channel intersection, comparable conditions | EEG | channel metadata available; condition comparability requires review | True | defer | raw pilot after condition review | ds007823 condition context and ds007605 PVT context are not the same. |
| cross_8 | Microstate exploratory feasibility | cross_dataset | channel intersection, comparable conditions | EEG | channel metadata available; condition comparability requires review | True | defer | raw pilot after condition review | ds007823 condition context and ds007605 PVT context are not the same. |
