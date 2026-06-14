# Risk Register

| Risk ID | Risk | Likelihood | Impact | Mitigation | Phase where assessed | Status |
| --- | --- | --- | --- | --- | --- | --- |
| R001 | ds007605 resting-state availability may differ from expectations. | Medium | High | Inventory tasks/runs/events before selecting analyses; use PVT-context EEG only if accurately described. | Phase 1 | open |
| R002 | Metadata labels may be incomplete or non-harmonizable. | High | High | Generate missingness and candidate-column audits; do not invent labels. | Phase 1 | open |
| R003 | Prior publications may overlap with ds007823. | Medium | Medium | Track dataset papers and distinguish reproduction from novel analysis. | Phase 1 | open |
| R004 | Channel-density mismatch may limit cross-dataset comparability. | High | High | Compute common-channel intersections and report missing channel effects. | Phase 1-2 | open |
| R005 | Artifact differences may mimic group effects. | Medium | High | Predefine QC thresholds and include QC covariates. | Phase 2-4 | open |
| R006 | Effects may not replicate. | Medium | High | Use convergence matrix and report uncertainty rather than overclaiming. | Phase 5 | open |
| R007 | Codex may create plausible but scientifically invalid preprocessing if not audited. | Medium | High | Require protocol review and checklist gates before raw processing. | Every phase | open |
| R008 | Optional packages may not install cleanly. | Medium | Medium | Keep optional dependencies separate and document missing packages. | Phase 0-2 | open |
| R009 | OpenNeuro downloads may be large or interrupted. | Medium | Medium | Use metadata-first access and dry-run plans before raw access. | Phase 0-1 | open |
| R010 | Clinical covariates may be missing or inconsistent. | High | High | Use model tiers and only include verified covariates. | Phase 1-4 | open |
| R011 | Project-local virtual environment under OneDrive can exceed Windows path limits. | Medium | Medium | Use short-path uv venv at `C:\Users\gbp34\.venvs\postcovid-eeg-py311`. | Phase 1 | mitigated |
| R012 | OpenNeuro CLI include patterns can fail when optional files are absent. | Medium | Medium | Query OpenNeuro metadata index, filter exact metadata filenames, and download exact URLs only. | Phase 1 | mitigated |
| R013 | Raw-pilot download could accidentally broaden beyond selected subjects. | Medium | High | Use exact OpenNeuro file-index paths, dry-run first, cap total size, and audit unselected-subject raw files. | Phase 2 | mitigated |
| R014 | ds007605 conservative QC may reject all epochs under current thresholds or units. | High | High | Patch ds007605-specific QC threshold/unit handling before scaling PVT preprocessing. | Phase 2 | open |
| R015 | Raw channel labels may not support direct cross-dataset 10-20 intersection. | High | High | Keep ds007605 mapping provisional and require montage/alias or region review before convergence. | Phase 2 | open |
| R016 | Expanded ds007823 pilot could still reveal condition-duration or QC attrition problems. | Medium | High | Audit eyes-open/eyes-closed durations, threshold sensitivity, and QC attrition before full-cohort scaling. | Phase 3A | open |
| R017 | Recovery labels may be inconsistent or semantically ambiguous. | Medium | Medium | Keep recovery deferred unless Phase 3A and human review support it. | Phase 3A | open |
| R018 | Feature missingness could differ by sampling strata. | Medium | High | Run a technical QC bias/attrition audit by group_original, sex, and condition without biological interpretation. | Phase 3A | open |
| R019 | ds007823 eyes-open/eyes-closed segmentation may not meet thresholds for every subject. | Medium | High | Require human review before Phase 3B; permit full-cohort scaling only with explicit condition policy. | Phase 3A | open |
| R020 | ds007823 full-cohort scaling may expose additional download or QC edge cases. | Medium | Medium | Require full-cohort dry-run, exact selected/all-subject manifest review, and continued raw-data ignore checks. | Phase 3B | open |
| R021 | Phase 3A clean seconds may double-count overlapping epochs. | High | High | Use `effective_clean_data_seconds` from merged retained intervals and fail if it exceeds condition or raw duration. | Phase 3B | mitigated in code; pending full run |
| R022 | Phase 3B semantic lock may remain pending. | High | High | Block full-cohort download, preprocessing, and feature extraction until approval is encoded. | Phase 3B | open |
| R023 | Phase 3B QC attrition may differ by group or sex. | Medium | High | Audit attrition as technical QC only, without biological interpretation. | Phase 3B | pending |
| R024 | Specparam or aperiodic fitting may be unstable. | Medium | Medium | Record status/failure reasons and label proxy fallback clearly. | Phase 3B | pending |
| R025 | ds007823 eyes-open pass count is low relative to eyes-closed. | High | High | Treat eyes-open as secondary/exploratory or exclude from first modeling unless human review approves. | Phase 4A | open |
| R026 | Subject-condition attrition could create technical QC imbalance by group or sex. | Medium | High | Summarize as technical QC attrition only and require human modeling review before using group/sex in inference. | Phase 4A | open |
| R027 | Aperiodic proxy values could be misinterpreted as final specparam outputs. | Medium | High | Mark proxy rows as `proxy_only_do_not_model_yet` and require final specparam implementation before modeling. | Phase 4A | open |
| R028 | Future modeling could overreach beyond the Phase 4A review gate. | Medium | High | Keep `allowed_for_inference_now=false` for analytic readiness rows and require a separate approval prompt. | Phase 4A | open |
| R029 | Raw-data safety could regress during later phases. | Low | High | Keep raw files ignored by git and do not copy raw EEG into docs/results. | Phase 4A | open |
| R030 | Phase 5 inference could be accidentally enabled before human approval. | Medium | High | Modeling lock keeps inference false and validation fails if enabled in Phase 4B. | Phase 4B | open |
| R031 | Outcome-based feature or condition selection could bias Phase 5. | Medium | High | Phase 4B selection uses semantic approval, QC readiness, missingness, and a priori feature policy only. | Phase 4B | open |
| R032 | Age is unavailable for ds007823 adjustment. | High | Medium | Document age as unavailable and avoid imputation or invented covariates. | Phase 4B | open |
| R033 | QC covariates could be overinterpreted as biological variables. | Medium | Medium | Treat QC covariates as sensitivity predictors and require human model-tier approval. | Phase 4B | open |
| R034 | ds007605 remains deferred and may require a separate QC patch path. | High | Medium | Keep ds007605 disabled in Phase 4B and document as deferred. | Phase 4B | open |
| R035 | Phase 5A implementation scaffolding could be mistaken for permission to run inference. | Medium | High | Require `scripts/30_validate_phase5a_modeling_lock.py` before any dataset/model/reporting command and fail blocked while approval is pending. | Phase 5A | open |
| R036 | Aperiodic proxy rows could leak into first-pass inference despite prior exclusion. | Low | High | Phase 5A config and validation forbid aperiodic proxy modeling unless later replaced by final approved specparam outputs. | Phase 5A | open |
| R037 | Recovery, eyes-open, ds007605, classifiers, or cross-dataset convergence could be pulled forward into first-pass inference. | Medium | High | Phase 5A config limits the post-approval first pass to approved ds007823 eyes-closed feature families and keeps all deferred scopes disabled. | Phase 5A | open |
| R038 | Eyes-open secondary/exploratory results could be overread despite lower retention. | Medium | High | Report eyes-open separately from eyes-closed and label it secondary/exploratory in datasets, models, figures, and reports. | Phase 5A | open |
| R039 | Phase 5A statistical outputs could be turned into causal or biomarker claims too early. | Medium | High | Reports use group-association wording and require later human interpretation before manuscript drafting. | Phase 5A | open |
| R040 | QC-adjusted tiers could become rank-deficient or collinear. | Medium | Medium | Run per-feature design audits and write explicit skip reasons rather than silently dropping covariates. | Phase 5A | open |
| R041 | Phase 5B sensitivity reruns could be mistaken for a new primary analysis. | Medium | High | Label sensitivity outputs as review-only and prohibit replacing Phase 5A primary outputs based on p-values. | Phase 5B | open |
| R042 | Diagnostic flags could be ignored when summarizing FDR-negative outputs. | Medium | Medium | Assign diagnostic and interpretation-readiness classes before any Phase 6 recommendation. | Phase 5B | open |
| R043 | Nominal-only exploratory eyes-open rows could be overinterpreted. | Medium | High | Classify nominal-only/FDR-negative rows as review flags or descriptive-only, not positive results. | Phase 5B | open |
