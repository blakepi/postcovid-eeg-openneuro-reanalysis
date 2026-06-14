# Phase 5 ds007823 Inference Readiness Recommendation

No inference was run, and no p-values, group effect sizes, classifiers, or scientific EEG claims were produced.

Recommendation: conditional. Phase 5 may proceed only after human approval and a modeling-lock update that explicitly authorizes inference.
| component | status | evidence | blockers | recommended_action | phase5_permission_required | notes |
| --- | --- | --- | --- | --- | --- | --- |
| semantic lock | ready_pending_human_approval | hash=3e4de9849490d17a; status=human_approved | none for ds007823 gate | retain lock and approve Phase 5 explicitly | yes | Semantic approval does not itself enable inference. |
| modeling lock | blocked | status=pending_human_modeling_approval | run_inferential_statistics=false | human must edit modeling lock before Phase 5 | yes | Phase 4B intentionally keeps inference disabled. |
| raw reading | ready_pending_human_approval | Phase 4A confirmed 169/169 loaded | none identified | carry audit into Phase 5 | yes | No raw files processed in Phase 4B. |
| preprocessing QC | conditional_ready | candidate_subject_conditions=194 | excluded rows require approved policy | approve exclusion rules | yes | Technical QC only. |
| clean-time invariants | ready_pending_human_approval | Phase 4A invariant audit passed | none identified | keep effective_clean_data_seconds as official metric | yes | Naive epoch seconds remain audit-only. |
| eyes-closed condition | ready_pending_human_approval | rows=15984; subjects=148 | requires human primary-condition approval | approve as primary candidate | yes | No outcome modeling run. |
| eyes-open condition | conditional_ready | rows=4968; subjects=46 | lower retention | decide secondary/exploratory/QC-only | yes | No outcome modeling run. |
| recovery condition | defer | semantic lock recovery deferred | not approved | keep excluded | yes | Recovery absent from candidate tables. |
| group labels | ready_pending_human_approval | Control/control and Covid/covid present | biological interpretation locked | approve Phase 5 use | yes | No group effects computed. |
| sex covariate | ready_pending_human_approval | sex present in candidate rows | none identified | approve model tier | yes | No sex-effect inference. |
| age covariate | not_supported | age absent/unavailable | cannot adjust for age unless externally verified | document limitation | yes | No imputation performed. |
| QC covariates | conditional_ready | clean time/rejection/bad channel covariates available | interpretation requires model-tier approval | approve sensitivity model tier | yes | Predictor-only design audit only. |
| frontal/central theta | ready_pending_human_approval | feature readiness table generated | human feature approval required | approve primary family | yes | No feature group comparison. |
| slowing index | ready_pending_human_approval | feature readiness table generated | human feature approval required | approve primary family | yes | No feature group comparison. |
| posterior alpha | ready_pending_human_approval | feature readiness table generated | human feature approval required | approve primary family | yes | No feature group comparison. |
| individual alpha frequency | ready_pending_human_approval | feature readiness table generated | human feature approval required | approve primary family | yes | No feature group comparison. |
| aperiodic proxy | defer | deferred_rows=1358 | proxy-only output not final specparam | exclude or run Phase 4C true specparam | yes | Do not model proxy rows. |
| multiple testing plan | needs_human_review | draft FDR within feature family | scope not human-approved | approve correction scope | yes | No p-values generated. |
| design matrix rank | needs_human_review | all_full_rank=False | review any rank issues | approve model tiers | yes | Predictor-only; no outcomes included. |
| excluded rows | needs_human_review | excluded_subject_condition_rows=144 | human exclusion policy required | approve exclusions | yes | Rows preserved with reasons. |
| provenance/hashes | ready_pending_human_approval | manifest_rows=5 | none identified | retain hashes | yes | Frozen table hashes recorded. |
| Phase 5 inference permission | blocked | run_inferential_statistics=false | human approval absent | do not proceed until lock updated | yes | Phase 4B does not enable inference. |
