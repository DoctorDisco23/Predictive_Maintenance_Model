# Benchmark infrastructure

The benchmark reads the verified loader and version 1.0.0 manifests. The schema and split generator have no dependency on the benchmark. The engine keeps the canonical predictor order, maps the five policy names from the frozen specification to ordered subsets, and extracts labels separately. Row IDs are one-based. Fit receives training predictors and both target columns. Predict receives only transformed predictors and must return one finite pair in compressor, turbine order per input.

Identity preprocessing retains the input scale. Standardisation uses training population means and standard deviations, with unit scale for a constant channel. No official observations were used to fit transformations during M2.5. The metric module computes individual coefficient errors, joint one-step success, range violations, speed-specific metrics, macro summaries and worst groups. Empty groups and constant targets have explicit undefined values. The operating-point scheme has asymmetric validation neighbours, particularly at 24 and 27 knots.

The engine checks schema version, experiment name, dataset and canonical JSON manifest digests, protocol/fold, policy, preprocessing, estimator/parameters, seed and mode. Configuration identity is SHA-256 of compact sorted-key JSON. Each evaluation records the configuration, feature order, partition counts, preprocessing parameters, row-level actuals and predictions, aggregate and regime scores, and separate runtime durations. Environment provenance records Git HEAD/status, Python and package versions.

Run `python -m naval_benchmark features` for feature inspection. Use `python -m naval_benchmark dry DATASET MANIFEST CONFIG` for an official dry run, or substitute `validate` or `plan` to inspect the configuration. This CLI offers no scientific fitting. Validation-mode evaluation only extracts train and validation rows. Final-test evaluation requires separate authorisation. Partitions can overlap across folds and the simulator grid provides no field uncertainty estimate. See [experimental protocol](experimental-protocol.md).

## Validation operator commands

From the repository root, use the pinned project-local environment. After the preparation commit, record its full hash once as the frozen revision and reuse that hash on every restart.

```powershell
$python = ".\.venv\validation\Scripts\python.exe"
$revision = git rev-parse HEAD
& $python -m naval_benchmark.validation inspect --revision $revision
& $python -m naval_benchmark.timing --smoke
# Full synthetic timing requires an operator-approved runtime budget.
& $python -m naval_benchmark.timing
# Execute the following only when official validation fitting is authorised.
& $python -m naval_benchmark.validation run --revision $revision
& $python -m naval_benchmark.validation progress --revision $revision
& $python -m naval_benchmark.validation select --revision $revision
```

The plan has 28 candidates per fold (1, 1, 4, 4, 6, 4 and 8 across B0–B6), totalling 588 validation fits and 147 eventual selected family/fold configurations. Frozen grids, primary Published policy, manifest identities and tie rules are in validation-plan.json. Final-test execution is disabled even with the legacy Boolean flag.

Execution and selection share artifacts/m27-validation/run.lock. Concurrent writers are prohibited. Progress only reads atomically published records. A stale lock requires manual confirmation that its PID is no longer executing. Preserve the abandoned lock for audit before manually removing it. Never remove an active lock. Results live in runs/, failures in failures/, and cumulative monotonic elapsed reservations in budget/. Completed records are reused only after checksum, configuration, partition and execution-environment verification. The frozen revision must equal HEAD, its execution source must be clean, and dependencies must match prior results. The unrelated README edit does not enter model execution.

Ctrl+C requests stopping after the active candidate completes and publishes its result. Reissue the same run command to resume verified results. The cumulative limit is 10,800 seconds. No new candidate starts after exhaustion, but an active fit may exceed the remaining budget. Abrupt termination or failure leaves an open reservation and blocks further execution. Do not delete budget records to resume. Manual audit is required and the conservative disposition is to treat the remaining budget as exhausted. Preserve corrupt or incomplete artifacts and failure records for review. Atomic publication never overwrites an existing completed result. A complete valid validation matrix is required for selection. Registry output is exclusive and its canonical JSON SHA-256 is printed.

Full-size synthetic timings use 10,593 training and 2,340 prediction rows, 16 inputs, and first/middle/last frozen configurations per family. They report preprocessing, fitting, prediction and publication costs separately. Per-family planning estimates use the largest sampled cost times the candidate count and 21 folds. They are workload-dependent estimates and provide no official performance evidence.
