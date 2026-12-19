# Execution checkpoint

M2.7A.1 preparation is ready for its final verification and dedicated local commit. Starting HEAD was 46cff0f2bc4f745f085c613b47effeb0eda424cf on development/m2-data-foundation. The unrelated README whitespace edit remains unstaged.

The plan defines 588 validation fits across 21 folds and seven families, with 147 eventual selected configurations. No official fits or final-test experiments have occurred. The engine rejects final-test execution even with its legacy authorisation flag.

Frozen execution uses the operator-supplied commit hash after this preparation commit, exact installed package versions and Python version. Artifacts bind these identities plus the dataset and candidate configuration. Execution and selection share one exclusive lock. Controlled-clock tests cover cumulative exhaustion, restart without refitting, interrupted reservation rejection and environment mismatch. Abrupt termination conservatively blocks automatic resumption. An active fit may exceed the remaining budget. Budget records must be preserved.

Targeted preparation tests passed 12/12. The independent reviewer confirmed the identity-variable correction and found no additional blocking findings in the reviewed mechanisms. The contention test uses nested lock acquisition. Full-size synthetic timing remains an operator action, with commands in benchmark-infrastructure.md. The earlier smoke used 40 training rows and B0 only.

After the dedicated preparation commit, record its full hash and use it for every invocation. Inspect with:
python -m naval_benchmark.validation inspect --revision COMMIT_HASH

Before official fitting, an operator must approve the synthetic timing budget and review the estimated study cost. Run progress, run and select commands as documented. Preserve the README edit and all artifact/budget records. Do not enable final-test execution. M2.7A execution, registry freezing, M2.7B, analysis and closure remain pending.
Final gate: full regression collected 121 and passed 121, with zero failures, skips or reported warnings. pip check passed. Dataset hash, preservation branch and protected files matched their baseline.
