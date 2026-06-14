# Phase 3B Post-Approval Work Log

- Update time UTC: 2026-06-13T22:48:22Z
- Working directory: `C:\Users\gbp34\OneDrive\Documents\COVID\postcovid-eeg-reproducibility`
- Git branch: `phase3b-ds007823-post-semantic-approval`
- Git commit: `unavailable`
- Python executable: `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe`
- Python version: `3.11.15`
- OS/platform: `Windows-10-10.0.26200-SP0`

## Commands run or intended sequence

- `python scripts\00_check_environment.py`
- `python -m pytest`
- `python -m ruff check .`
- `python scripts\12_validate_ds007823_semantic_lock.py`
- `python scripts\13_plan_ds007823_full_download.py`
- `python scripts\14_download_ds007823_full_raw.py --dry-run`
- `python scripts\14_download_ds007823_full_raw.py --execute`
- `python scripts\15_validate_ds007823_full_raw.py`
- `python scripts\16_preprocess_ds007823_full.py`
- `python scripts\17_extract_ds007823_full_features.py`
- `python scripts\18_review_ds007823_full_qc_features.py`
- `python scripts\19_generate_phase3b_ds007823_postapproval_report.py`
- `python -m pytest`
- `python -m ruff check .`
