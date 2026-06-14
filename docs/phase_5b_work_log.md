# Phase 5B Work Log

- start_time_recorded: 2026-06-14T13:26:37.175717-04:00
- branch: phase5b-ds007823-statistical-review
- git_commit: unavailable
- python_executable: C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe
- python_version: 3.11.15 (main, Jun  2 2026, 22:29:49) [MSC v.1944 64 bit (AMD64)]
- os_platform: Windows-10-10.0.26200-SP0
- phase5a_files_found: True

## Commands run

- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\00_check_environment.py`
- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe -m pytest`
- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe -m ruff check .`
- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\34_validate_phase5b_inputs.py`
- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\35_review_phase5a_results.py`
- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\36_run_phase5b_sensitivity.py`
- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\37_classify_phase5b_robustness.py`
- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\38_generate_phase5b_report.py`
- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe -m pytest`
- `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe -m ruff check .`

## Recommendation

Phase 5C targeted robustness/model-review is recommended before manuscript interpretation, with special attention to diagnostic flags and influence-sensitive rows. Eyes-closed may be reviewed as FDR-negative only with diagnostic caveats.
