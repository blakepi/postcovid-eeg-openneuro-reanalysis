# Phase 3 Readiness Recommendation

Recommendation: proceed to Phase 3A, ds007823 pilot expansion only. ds007605 needs QC threshold/unit review before PVT pipeline expansion. Cross-dataset convergence remains deferred.

Do not proceed to full inferential modeling until group semantics, condition mappings, and common-channel handling are approved.

## Readiness Matrix

| component | dataset | phase3_status | evidence | blockers | recommended_phase3_action | notes |
| --- | --- | --- | --- | --- | --- | --- |
| raw reading | ds007823 | ready_for_phase3 | loaded_files=4 |  | expand cautiously | No scientific EEG claims are made from Phase 2. |
| channel mapping | ds007823 | conditional_ready | raw channel audit generated | Common-channel mappings remain provisional. | within-dataset processing can proceed; cross-dataset review still needed | No scientific EEG claims are made from Phase 2. |
| pilot QC retention | ds007823 | conditional_ready | qc_completed_files=4 |  | expand only after reviewing QC rows | No scientific EEG claims are made from Phase 2. |
| PSD/bandpower smoke test | ds007823 | conditional_ready | feature_rows=4 |  | use as implementation smoke test only | No scientific EEG claims are made from Phase 2. |
| raw reading | ds007605 | ready_for_phase3 | loaded_files=4 |  | expand cautiously | No scientific EEG claims are made from Phase 2. |
| channel mapping | ds007605 | conditional_ready | raw channel audit generated | Common-channel mappings remain provisional. | within-dataset processing can proceed; cross-dataset review still needed | No scientific EEG claims are made from Phase 2. |
| pilot QC retention | ds007605 | needs_code_fix | qc_completed_files=0 | Pilot preprocessing did not complete. | expand only after reviewing QC rows | No scientific EEG claims are made from Phase 2. |
| PSD/bandpower smoke test | ds007605 | needs_code_fix | feature_rows=0 | Feature smoke test did not compute. | use as implementation smoke test only | No scientific EEG claims are made from Phase 2. |
| eyes-closed segmentation | ds007823 | needs_human_review | no matching rows | Semantic review required. | review before scaling | No scientific EEG claims are made from Phase 2. |
| eyes-open segmentation | ds007823 | needs_human_review | no matching rows | Semantic review required. | review before scaling | No scientific EEG claims are made from Phase 2. |
| recovery segment | ds007823 | needs_human_review | event audit generated | Semantic review required. | review before scaling | No scientific EEG claims are made from Phase 2. |
| PVT event parsing | ds007605 | needs_human_review | event audit generated | Semantic review required. | review before scaling | No scientific EEG claims are made from Phase 2. |
| PVT reaction-time feasibility | ds007605 | needs_human_review | event audit generated | Semantic review required. | review before scaling | No scientific EEG claims are made from Phase 2. |
| PVT baseline/inter-trial window feasibility | ds007605 | needs_human_review | event audit generated | Semantic review required. | review before scaling | No scientific EEG claims are made from Phase 2. |
| common-channel mapping | cross_dataset | conditional_ready | common_channels=none; status=requires_more_raw_pilot | Cross-dataset condition and channel review still required. | defer convergence until human review | No scientific EEG claims are made from Phase 2. |
| shared spectral feature extraction | cross_dataset | conditional_ready | common_channels=none; status=requires_more_raw_pilot | Cross-dataset condition and channel review still required. | defer convergence until human review | No scientific EEG claims are made from Phase 2. |
| posterior alpha feasibility | cross_dataset | conditional_ready | common_channels=none; status=requires_more_raw_pilot | Cross-dataset condition and channel review still required. | defer convergence until human review | No scientific EEG claims are made from Phase 2. |
| IAF feasibility | cross_dataset | conditional_ready | common_channels=none; status=requires_more_raw_pilot | Cross-dataset condition and channel review still required. | defer convergence until human review | No scientific EEG claims are made from Phase 2. |
| slowing-index feasibility | cross_dataset | conditional_ready | common_channels=none; status=requires_more_raw_pilot | Cross-dataset condition and channel review still required. | defer convergence until human review | No scientific EEG claims are made from Phase 2. |
| aperiodic feature feasibility | cross_dataset | conditional_ready | common_channels=none; status=requires_more_raw_pilot | Cross-dataset condition and channel review still required. | defer convergence until human review | No scientific EEG claims are made from Phase 2. |
| condition comparability | cross_dataset | defer | common_channels=none; status=requires_more_raw_pilot | Cross-dataset condition and channel review still required. | defer convergence until human review | No scientific EEG claims are made from Phase 2. |
| cross-dataset convergence framing | cross_dataset | defer | common_channels=none; status=requires_more_raw_pilot | Cross-dataset condition and channel review still required. | defer convergence until human review | No scientific EEG claims are made from Phase 2. |
