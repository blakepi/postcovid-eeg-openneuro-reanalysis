# Final DOI Metadata Update Report

## 1. Files inspected

- `README.md`
- `CITATION.cff`
- `.zenodo.json`
- `references.bib`
- `manuscript/postcovid_eeg_openneuro_manuscript.md`
- `manuscript/postcovid_eeg_openneuro_manuscript_polished.md`
- `manuscript/postcovid_eeg_openneuro_supplement.md`
- `manuscript/postcovid_eeg_openneuro_supplement_polished.md`
- `manuscript/manuscript_asset_index.md`
- `docs/submission_readiness_qa_report.md`
- `docs/submission_checklist.md`
- `docs/response_to_reviewers_prep.md`
- `results/tables/submission_citation_audit.csv`
- `results/tables/submission_readiness_output_manifest.csv`

## 2. Files changed

- `README.md`
- `CITATION.cff`
- `.zenodo.json`
- `references.bib`
- `manuscript/postcovid_eeg_openneuro_manuscript.md`
- `manuscript/postcovid_eeg_openneuro_manuscript_polished.md`
- `manuscript/postcovid_eeg_openneuro_supplement.md`
- `manuscript/postcovid_eeg_openneuro_supplement_polished.md`
- `manuscript/manuscript_asset_index.md`
- `docs/submission_readiness_qa_report.md`
- `docs/submission_checklist.md`
- `docs/response_to_reviewers_prep.md`
- `results/tables/submission_citation_audit.csv`
- `results/tables/submission_readiness_output_manifest.csv`
- `docs/final_doi_metadata_update_work_log.md`

## 3. DOI locations inserted

- README DOI badge, citation section, data/code availability, and release status.
- `CITATION.cff` DOI, repository, version, release date, and MIT license metadata.
- `.zenodo.json` archive metadata.
- Manuscript and supplement Data/Code Availability statements.
- `references.bib` archived release citation.
- Submission-readiness docs and release manifests.

## 4. Phone-number search result

Pending final privacy check.

## 5. Raw-data safety check

Initial tracked raw-data check returned no matching tracked raw EEG/data raw paths. Final staged raw-data check is pending.

## 6. Tests/lint status

Pending final validation.

## 7. Commit hash

Pending metadata-only commit. The final commit hash will be reported after commit creation.

## 8. Tag/release status

Pending `v1.0.2` tag push and GitHub release creation.

## 9. Zenodo archival note

Zenodo DOI `10.5281/zenodo.20692643` is recorded as the archived release DOI. If GitHub-Zenodo integration is enabled for this repository, the pushed `v1.0.2` tag should trigger or update the Zenodo archival workflow according to repository integration settings.

## 10. Unresolved issues

- Confirm GitHub release creation after push.
- Confirm Zenodo receives `v1.0.2` if automatic archiving is enabled.
- Do not stage local raw data or untracked data folders.

## Final validation before commit

- Phone-number search result: no `202-809-8046` matches in public-facing files.
- DOI placeholder search: no DOI/Zenodo placeholder matches; `Target journal: TBD` remains intentionally as a journal-selection placeholder.
- `.zenodo.json` parse: passed.
- Tests/lint status: environment check passed; pytest reported 130 passed; Ruff reported all checks passed.
- Raw-data safety: tracked raw-data check returned no matches; final staged raw-data check is pending immediately before commit.
