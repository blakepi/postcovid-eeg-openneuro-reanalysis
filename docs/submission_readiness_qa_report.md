# Submission Readiness QA Report

## 1. Files reviewed

- `manuscript/postcovid_eeg_openneuro_manuscript.md`
- `manuscript/postcovid_eeg_openneuro_supplement.md`
- `manuscript/manuscript_asset_index.md`
- `docs/one_shot_analysis_to_manuscript_completion_report.md`
- `docs/one_shot_autonomous_decisions_log.md`
- `docs/one_shot_limitations_and_risk_register_update.md`
- `references.bib`
- `results/tables/one_shot_ds007823_reduced_model_fdr_results.csv`
- `results/tables/one_shot_ds007823_final_results_summary.csv`
- `results/tables/one_shot_ds007823_final_model_recommendation.csv`
- `results/tables/one_shot_ds007605_rescue_decision.csv`
- `results/tables/one_shot_ds007605_amplitude_unit_audit.csv`
- `results/tables/one_shot_cross_dataset_status.csv`

## 2. Files created

- `scripts/57_submission_readiness_package.py`
- `config/submission_readiness.yaml`
- `manuscript/postcovid_eeg_openneuro_manuscript_polished.md`
- `manuscript/postcovid_eeg_openneuro_supplement_polished.md`
- `results/tables/submission_numeric_claim_audit.csv`
- `results/tables/submission_figure_table_callout_audit.csv`
- `results/tables/submission_citation_audit.csv`
- `docs/internal_reviewer_critique.md`
- `docs/submission_checklist.md`
- `docs/response_to_reviewers_prep.md`
- `docs/submission_readiness_work_log.md`
- `docs/submission_readiness_qa_report.md`
- `results/tables/submission_readiness_output_manifest.csv`
- `results/logs/submission_readiness_git_status_ignored.txt`
- `references.bib`

## 3. Commands run

- `git checkout -b submission-readiness-pass`: succeeded.
- `python scripts\00_check_environment.py`: passed at startup.
- `python -m pytest`: startup status 130 passed.
- `python -m ruff check .`: startup status passed.
- `pandoc --version`: failed because Pandoc is not available on PATH.
- `python scripts\57_submission_readiness_package.py`: completed.
- Final environment/test/lint/git-status commands: pending final wrapper.

## 4. Tests/lint status

Startup environment, tests, and lint passed. Final status is appended after the final wrapper.

## 5. Manuscript structural status

- Title: present and avoids positive biomarker framing.
- Abstract: present with OpenNeuro context, sample counts, primary negative result, exploratory eyes-open status, ds007605 deferral, and limitations.
- Keywords: present.
- Introduction: present.
- Methods: present and aligned to actual pipeline outputs.
- Results: present with verified numbers and cautious language.
- Discussion: present with limitations and future work.
- Data and code availability: present.
- Ethics/open-data statement: present.
- Author contributions placeholder: present.
- Conflicts of interest placeholder: present.
- Funding placeholder: present.
- References: present as `references.bib` handoff.

The supplement includes Supplementary Methods, Supplementary QC, Supplementary Statistical Details, Supplementary Tables/Figures Index, Deferred ds007605 details, Reproducibility details, and Extended limitations.

## 6. Numeric claim audit summary

The numeric audit contains 18 rows. All audited numerical claims were verified against generated one-shot outputs or documented source metadata. No unsupported numerical claim was retained in the polished manuscript package.

## 7. Figure/table callout audit summary

The callout audit contains 10 rows. The five manuscript figures and five manuscript tables exist and are called out in the polished manuscript/supplement package. Captions use descriptive language and avoid positive biological overclaiming.

## 8. Citation audit summary

The citation audit records all citations used in the polished manuscript/supplement and all retained project bibliography entries. Core cited sources have BibTeX entries and online verification URLs where available. No obvious placeholder citation markers were detected. Unused project-wide bibliography entries are intentionally retained for pipeline history but should be pruned if the target journal renders the entire `.bib` file.

## 9. Major edits made

- Replaced the skeletal manuscript copy with a polished, submission-oriented Markdown draft while preserving the original file.
- Strengthened the abstract with explicit sample counts, model formula, primary negative result, eyes-open exploratory status, and ds007605 deferral.
- Added figure and table callouts for all generated manuscript assets.
- Clarified the model-choice rationale and kept QC covariates as sensitivity-only.
- Expanded limitations, especially missing age, limited clinical covariates, eyes-open attrition, no final aperiodic modeling, and no ds007605/cross-dataset inference.
- Added citation-supported context without changing the scientific conclusion.

## 10. Remaining issues

- Human coauthors should review prose, figures, and target-journal fit.
- Target journal, author contributions, conflicts of interest, funding, and any required ethics boilerplate remain placeholders.
- Pandoc is unavailable, so DOCX/PDF export was not created.
- ds007605 remains deferred and should not be described as replication.
- The manuscript is not yet submitted.

## 11. Submission-readiness verdict

Ready for human coauthor review. Not yet ready for journal submission until target-journal formatting, human figure inspection, author/funding/conflict placeholders, and reference-style decisions are completed.

## 12. Suggested next human actions

1. Choose a target journal.
2. Review the polished manuscript and supplement for tone and completeness.
3. Inspect all figures visually.
4. Decide whether to prune unused entries from `references.bib`.
5. Complete author contributions, funding, conflicts, and any journal-required ethics language.

## Final command outcomes

Pending final command wrapper.

## Final command outcomes

- `python scripts\00_check_environment.py` -> passed.
- `python -m pytest` -> 130 passed in 10.97s.
- `python -m ruff check .` -> All checks passed!.
- `git status --ignored > results\logs\submission_readiness_git_status_ignored.txt` -> completed after this log update.

## DOI Metadata Update

The reviewer-facing release is archived on Zenodo at DOI `10.5281/zenodo.20692643` (https://doi.org/10.5281/zenodo.20692643). v1.0.2 is a metadata-only DOI/citation update; scientific analyses, figures, tables, and conclusions are unchanged.
