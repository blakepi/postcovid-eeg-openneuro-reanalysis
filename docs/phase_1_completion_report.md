# Phase 1 Completion Report

Phase 1 completed with a conditional Phase 2 recommendation.

## Metadata Boundary

No raw EEG files were intentionally downloaded. No raw EEG preprocessing, EEG feature extraction, group statistics, or scientific EEG findings were produced.

## Dataset Inventory

| dataset | name | bids_version | license | dataset_doi | authors | participant_rows | participant_columns | duplicate_participant_ids | downloaded_files | raw_like_files | tasks | sessions | runs | sidecar_count | sampling_frequencies | references | channel_file_count | channel_count_values | event_file_count | event_columns | event_labels | event_type_values | event_value_codes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ds007823 | A COVID-19 survivors and close contacts EEG dataset | 1.6.0 | CC0 | doi:10.18112/openneuro.ds007823.v1.0.1 | Ana Calzada-Reyes; Eduardo Aubert-Vázquez; Lidice Galán-García; Maria Luisa Bringas-Vega; Trinidad Virués-Alba; Lidia Charroó-Ruiz; Yanely Acosta-Imás; Mitchell Valdés-Sosa; Laura Perez-Mayo; Joel Gutiérrez-Gil; Antonio Caballero-Moreno; Miguel Angel Alvarez; Norge Santiesteban; Javier Vicente Sánchez-Lopez; Annette Valdés-Virués; Elba Elvira Varona-Galindo; Elizabeth Méndez-Parra; Joviana Castro-Valiente; Leyanis Ramos-Hernández; Mabel Whilby-Santiesteban; Thelma Luz Carrillo-Alfonso; Shahwar Yasir; Yu Kin; Peng Ren; Dezhong Yao; Luo Cheng; Roberto Rodriguez-Labrada; Pedro Valdés-Sosa | 169 | participant_id, sex, group, COVID_symptoms, COVID_severity, Days_in_hospital | 0 | 1023 | 0 | COVID |  |  | 169 | 200 | common | 169 | 22 | 169 | onset,duration,trial_type,value,sample | LLAMANDO; discontinuity; eyes_closed; eyes_open; photic_stimulation; recovery |  | 2; 49; 5; 65; 66; 70; 71 |
| ds007605 | EPOC | 1.8.0 | CC0 | doi:10.18112/openneuro.ds007605.v1.0.0 | ["Christian Neumann"; "Johanna Geritz"; "Julian Keil"; "Walter Maetzler"; "Julius Welzel"] | 98 | participant_id, age, sex, group, years_of_education, neurological_diseases_1, tmt_a_time, tmt_b_time, facit_f_FS, hads_a_total_score, hads_d_total_score, psqi_total_score, moca, pvt_reaction_time, nback_miss_1, group_Fatigue, alpha_peak_power_Pre, theta_peak_power_Pre, alpha_peak_power_Post, theta_peak_power_Post, bad_trials, bad_channels, bad_segments | 0 | 395 | 0 | pvt |  |  | 97 | 1000 | REF | 97 | 128 | 97 | onset,duration,sample,type,value |  | Markers | BL start; BP; Experiment start; Trial start |

## Channel/Event Feasibility

| region | candidate_channels | present_in_ds007823 | present_in_ds007605 | common_channels | status | notes |
| --- | --- | --- | --- | --- | --- | --- |
| frontal | Fp1,Fp2,F3,F4,F7,F8,Fz | F3,F4,F7,F8,FP1,FP2,FZ |  |  | unsupported | Metadata-only channel audit; raw montage still requires Phase 2 verification. |
| central | C3,C4,Cz | C3,C4,CZ |  |  | unsupported | Metadata-only channel audit; raw montage still requires Phase 2 verification. |
| temporal | T7,T8,P7,P8 |  |  |  | unsupported | Metadata-only channel audit; raw montage still requires Phase 2 verification. |
| parietal | P3,P4,Pz | P3,P4,PZ |  |  | unsupported | Metadata-only channel audit; raw montage still requires Phase 2 verification. |
| occipital | O1,O2,Oz | O1,O2 |  |  | unsupported | Metadata-only channel audit; raw montage still requires Phase 2 verification. |
| posterior | P3,P4,Pz,O1,O2,Oz | O1,O2,P3,P4,PZ |  |  | unsupported | Metadata-only channel audit; raw montage still requires Phase 2 verification. |

## Analysis Feasibility

| analysis_id | dataset | support_status | phase_2_action |
| --- | --- | --- | --- |
| 823_group | ds007823 | supported_for_phase2 | raw pilot after label review |
| 823_ec | ds007823 | supported_for_phase2 | pilot one or two subjects |
| 823_eo | ds007823 | supported_for_phase2 | pilot one or two subjects |
| 823_eceo | ds007823 | supported_for_phase2 | pilot segmentation |
| 823_symptoms | ds007823 | partly_supported_needs_human_review | review phenotype dictionary |
| 605_group | ds007605 | partly_supported_needs_human_review | review group semantics |
| 605_fatigue | ds007605 | supported_for_phase2 | raw PVT pilot |
| 605_facit | ds007605 | supported_for_phase2 | raw PVT pilot |
| 605_hads | ds007605 | supported_for_phase2 | raw PVT pilot |
| 605_psqi | ds007605 | supported_for_phase2 | raw PVT pilot |
| 605_pvt_behavior | ds007605 | supported_for_phase2 | define PVT metrics |
| 605_pvt_eeg | ds007605 | supported_for_phase2 | pilot one or two subjects |
| 605_rest | ds007605 | unsupported_from_metadata | do not plan rest analysis unless new metadata appears |
| 605_pvt_baseline | ds007605 | unclear_needs_raw_pilot | inspect raw timing |
| cross_1 | cross_dataset | defer | raw pilot after condition review |
| cross_2 | cross_dataset | defer | raw pilot after condition review |
| cross_3 | cross_dataset | defer | raw pilot after condition review |
| cross_4 | cross_dataset | defer | raw pilot after condition review |
| cross_5 | cross_dataset | defer | raw pilot after condition review |
| cross_6 | cross_dataset | defer | raw pilot after condition review |
| cross_7 | cross_dataset | defer | raw pilot after condition review |
| cross_8 | cross_dataset | defer | raw pilot after condition review |

## Recommendation

Proceed to Phase 2 conditionally with a small raw-data pilot. Do not start full preprocessing until metadata semantics and condition comparability are reviewed.
