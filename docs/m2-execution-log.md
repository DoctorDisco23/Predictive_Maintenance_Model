# Phase M2 execution log

## M2.5

Started at 195864c09ce284d10585cc25521129a8968f9df7 on development/m2-data-foundation. Preflight verified preservation ancestry, official dataset checksum, both M2.4 commits, 54 dataset tests and 32 framework tests, with zero failures, skips or reported warnings. Regenerated all 21 folds under .venv/preflight-184810aaaecc4df78afc7e7aa53ad027. Host reported 18 logical CPUs, 3.5 GiB available RAM and 428 GiB free disk. CPython 3.13.11, pytest 9.0.2 and PyYAML 6.0.3. Synthetic-only execution and official dry runs precede estimator implementation. No field or temporal claims.
Gate run: python -B -m pytest -p no:cacheprovider -ra tests research_framework/tests/m3. All 94 tests passed, including synthetic benchmark execution and official dry run, zero failures, skips or reported warnings. No official fitting.

## M2.6

Started from 8f5af4a5c83ada71e17815f40a6d592221b0f625. The baseline families, configurations and selection rule are defined in naval_benchmark/baselines.py and documented in statistical-baselines.md. The primary policy is Published. CPython 3.13.11, NumPy 2.2.6, scikit-learn 1.7.2, SciPy 1.18.1, pytest 9.0.2 and PyYAML 6.0.3 were used. Full environment pins are in benchmark-requirements.txt. pip check found no broken requirements. The full regression command `python -B -m pytest -p no:cacheprovider -ra tests research_framework/tests/m3` collected and passed 109 tests with zero failures, skips or reported warnings. Synthetic timing is documented in statistical-baselines.md. The unexpected README whitespace change was preserved separately. No official-data fitting occurred.
M2.7A.1 closure: 12 focused tests passed; independent read-only review confirmed identity correction and no remaining blocking findings in reviewed paths. Full regression passed 121/121, zero skips or reported warnings; pip check passed. Protected files, dataset and preservation branch verified. No official fitting. Commands and conservative recovery semantics are in benchmark-infrastructure.md.

M2.7 primary final execution completed 147/147. Original 588 validation results and 147 registry selections retained. Actual cumulative compute 1220.9725667000021 seconds. The final implementation revision, registry and artifact paths are recorded in execution-checkpoint.md. Final results report and analysis script are included in the closure change. Secondary fixed-parameter feature-policy ablations deferred. No M2.8 implementation.

M2.8 audit verified 588 validation and 147 final artifacts. Regression 124 passed, 0 failed, 0 skipped, 1 existing runpy warning; pip check passed. Reproduction/decision record, compact checksum inventory and M3 readiness delivered. No new fitting. README edit preserved separately.
