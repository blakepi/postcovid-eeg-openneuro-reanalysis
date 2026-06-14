PY ?= python

.PHONY: check-env download-metadata inventory harmonize-metadata phase0-report phase1-report test lint phase0 phase1 phase2-select-pilot phase2-download-raw-dry-run phase2-download-raw phase2-validate-raw phase2-preprocess phase2-smoke-test phase2-report phase2 phase3a-select phase3a-download-dry-run phase3a-download phase3a-validate phase3a-preprocess phase3a-features phase3a-reports phase3a

check-env:
	$(PY) scripts/00_check_environment.py

download-metadata:
	$(PY) scripts/01_download_metadata.py --dataset all

inventory:
	$(PY) scripts/02_bids_inventory.py --dataset all

harmonize-metadata:
	$(PY) scripts/03_harmonize_metadata.py --dataset all

phase0-report:
	$(PY) scripts/04_generate_phase0_report.py

phase1-report:
	$(PY) scripts/05_generate_phase1_report.py

test:
	$(PY) -m pytest

lint:
	$(PY) -m ruff check .

phase0: check-env download-metadata inventory harmonize-metadata phase0-report

phase1: check-env download-metadata inventory harmonize-metadata phase0-report phase1-report test lint

phase2-select-pilot:
	$(PY) scripts/06_select_pilot_subjects.py --dataset all

phase2-download-raw-dry-run:
	$(PY) scripts/07_download_raw_pilot.py --dataset all --dry-run

phase2-download-raw:
	$(PY) scripts/07_download_raw_pilot.py --dataset all --execute

phase2-validate-raw:
	$(PY) scripts/08_validate_raw_pilot.py --dataset all

phase2-preprocess:
	$(PY) scripts/09_run_pilot_preprocessing.py --dataset all

phase2-smoke-test:
	$(PY) scripts/10_run_feature_smoke_test.py --dataset all

phase2-report:
	$(PY) scripts/11_generate_phase2_report.py

phase2: check-env test lint phase2-select-pilot phase2-download-raw-dry-run phase2-report

phase3a-select:
	$(PY) scripts/12_phase3a_select_ds007823_subjects.py --n 32

phase3a-download-dry-run:
	$(PY) scripts/13_phase3a_download_ds007823.py --dry-run

phase3a-download:
	$(PY) scripts/13_phase3a_download_ds007823.py --execute

phase3a-validate:
	$(PY) scripts/14_phase3a_validate_ds007823_raw.py

phase3a-preprocess:
	$(PY) scripts/15_phase3a_run_ds007823_preprocessing.py --threshold-sensitivity

phase3a-features:
	$(PY) scripts/16_phase3a_extract_ds007823_features.py

phase3a-reports:
	$(PY) scripts/17_phase3a_generate_reports.py

phase3a: check-env test lint phase3a-select phase3a-download-dry-run phase3a-reports

.PHONY: phase3b-validate-semantics phase3b-download-dry-run phase3b-download phase3b-validate-raw phase3b-preprocess phase3b-features phase3b-audit phase3b-report phase3b
.PHONY: phase3b-validate-lock phase3b-plan-download phase3b-extract-features phase3b-review-qc-features phase3b-postapproval

phase3b-validate-semantics:
	$(PY) scripts/12_validate_ds007823_semantic_lock.py

phase3b-validate-lock:
	$(PY) scripts/12_validate_ds007823_semantic_lock.py

phase3b-plan-download:
	$(PY) scripts/13_plan_ds007823_full_download.py

phase3b-download-dry-run:
	$(PY) scripts/14_download_ds007823_full_raw.py --dry-run

phase3b-download:
	$(PY) scripts/14_download_ds007823_full_raw.py --execute

phase3b-validate-raw:
	$(PY) scripts/15_validate_ds007823_full_raw.py

phase3b-preprocess:
	$(PY) scripts/16_preprocess_ds007823_full.py

phase3b-features:
	$(PY) scripts/17_extract_ds007823_full_features.py

phase3b-extract-features:
	$(PY) scripts/17_extract_ds007823_full_features.py

phase3b-audit:
	$(PY) scripts/18_review_ds007823_full_qc_features.py

phase3b-review-qc-features:
	$(PY) scripts/18_review_ds007823_full_qc_features.py

phase3b-report:
	$(PY) scripts/19_generate_phase3b_ds007823_postapproval_report.py

phase3b: check-env test lint phase3b-validate-semantics phase3b-report

phase3b-postapproval: check-env test lint phase3b-validate-lock phase3b-plan-download phase3b-download-dry-run

.PHONY: phase4a-validate phase4a-qc-review phase4a-feature-readiness phase4a-figures phase4a-report phase4a

phase4a-validate:
	$(PY) scripts/20_validate_phase4a_lock_and_inputs.py

phase4a-qc-review:
	$(PY) scripts/21_run_ds007823_qc_review.py

phase4a-feature-readiness:
	$(PY) scripts/22_run_ds007823_feature_readiness_review.py

phase4a-figures:
	$(PY) scripts/23_generate_phase4a_qc_figures.py

phase4a-report:
	$(PY) scripts/24_generate_phase4a_report.py

phase4a: phase4a-validate phase4a-qc-review phase4a-feature-readiness phase4a-figures phase4a-report

.PHONY: phase4b-validate-lock phase4b-build-candidates phase4b-feature-readiness phase4b-design-audit phase4b-report phase4b

phase4b-validate-lock:
	$(PY) scripts/25_validate_modeling_lock.py --dataset ds007823

phase4b-build-candidates:
	$(PY) scripts/26_build_ds007823_model_candidate_tables.py

phase4b-feature-readiness:
	$(PY) scripts/27_audit_ds007823_feature_readiness_for_modeling.py

phase4b-design-audit:
	$(PY) scripts/28_build_ds007823_design_matrix_audit.py

phase4b-report:
	$(PY) scripts/29_generate_phase4b_modeling_unlock_report.py

phase4b: phase4b-validate-lock phase4b-build-candidates phase4b-feature-readiness phase4b-design-audit phase4b-report

.PHONY: phase5a-validate-lock phase5a-build-dataset phase5a-audit-designs phase5a-run-models phase5a-sensitivity phase5a-figures phase5a-report phase5a-postapproval phase5a

phase5a-validate-lock:
	$(PY) scripts/30_validate_phase5a_modeling_lock.py

phase5a-build-dataset:
	$(PY) scripts/31_build_phase5a_analysis_dataset.py

phase5a-audit-designs:
	$(PY) scripts/32_audit_phase5a_designs.py

phase5a-run-models:
	$(PY) scripts/33_run_phase5a_inference.py

phase5a-sensitivity:
	$(PY) scripts/34_summarize_phase5a_sensitivity.py

phase5a-figures:
	$(PY) scripts/35_make_phase5a_figures.py

phase5a-report:
	$(PY) scripts/36_generate_phase5a_report.py

phase5a-postapproval: check-env test lint phase5a-validate-lock phase5a-build-dataset phase5a-audit-designs phase5a-run-models phase5a-sensitivity phase5a-figures phase5a-report

phase5a: phase5a-postapproval

.PHONY: phase5b-validate phase5b-review-results phase5b-sensitivity phase5b-classify phase5b-report phase5b

phase5b-validate:
	$(PY) scripts/34_validate_phase5b_inputs.py

phase5b-review-results:
	$(PY) scripts/35_review_phase5a_results.py

phase5b-sensitivity:
	$(PY) scripts/36_run_phase5b_sensitivity.py

phase5b-classify:
	$(PY) scripts/37_classify_phase5b_robustness.py

phase5b-report:
	$(PY) scripts/38_generate_phase5b_report.py

phase5b: check-env test lint phase5b-validate phase5b-review-results phase5b-sensitivity phase5b-classify phase5b-report

.PHONY: one-shot-validate one-shot-ds007823 one-shot-ds007605 one-shot-cross-dataset one-shot-figures-tables one-shot-manuscript one-shot-report one-shot

one-shot-validate:
	$(PY) scripts/50_one_shot_validate_inputs.py

one-shot-ds007823:
	$(PY) scripts/51_one_shot_ds007823_final_analysis.py

one-shot-ds007605:
	$(PY) scripts/52_one_shot_ds007605_rescue.py

one-shot-cross-dataset:
	$(PY) scripts/53_one_shot_cross_dataset.py

one-shot-figures-tables:
	$(PY) scripts/54_one_shot_make_figures_tables.py

one-shot-manuscript:
	$(PY) scripts/55_one_shot_make_manuscript.py

one-shot-report:
	$(PY) scripts/56_one_shot_final_report.py

one-shot: check-env test lint one-shot-validate one-shot-ds007823 one-shot-ds007605 one-shot-cross-dataset one-shot-figures-tables one-shot-manuscript one-shot-report
