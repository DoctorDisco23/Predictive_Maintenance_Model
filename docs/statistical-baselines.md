# Prespecified statistical references

The primary policy is **Published** (all 16 canonical predictors). Seed 316 applies throughout. Features are retained in canonical order. The following candidate order is frozen before fitting on the official grid.

| Family | Formulation and scientific purpose | Candidates |
| --- | --- | --- |
| B0 | Constant training-target means, independent of predictors | One |
| B1 | Multi-output least squares with intercept. Dense rank-revealing least squares handles collinear and constant channels. Coefficients have no established physical meaning. | One |
| B2 | Ridge minimises squared error plus alpha times squared coefficient norm on training-standardised predictors, with an unpenalised intercept | alpha 10, 1, 0.1, 0.001 |
| B3 | Ridge on degree-two main, square and interaction terms. Standardise inputs, expand without bias and standardise expanded terms on training only. At 16 inputs there are 152 terms, about 15 MB for one dense full-grid matrix. | Same alpha order |
| B4 | Mean of neighbours under Euclidean distance on training-standardised features | 21, 9, 3 neighbours crossed with uniform, distance weights |
| B5 | Bootstrap forest averaging 100 multi-output regression trees | depths 12, unlimited crossed with minimum leaf sizes 4, 1 |
| B6 | Independent histogram gradient boosting per target, squared-error loss, no early stopping or internal validation | 100, 200 iterations crossed with 15, 31 maximum leaves and learning rates 0.05, 0.1 |

Use one fitting process with single-thread BLAS/OpenMP and estimator workers. Linear prediction may extrapolate poorly, polynomial extrapolation may amplify errors, and neighbours and forest averages have limited extrapolation beyond training support. Boosting models approximate piecewise responses and do not enforce physical boundary behaviour.

For each fold and family independently minimise half the sum of compressor MAE/0.050 and turbine MAE/0.025. Within absolute tolerance 1e-12 of the minimum, take the first candidate in the listed Cartesian order, preferring stronger regularisation, larger neighbourhoods or simpler trees as applicable. Report all frozen metrics. Selection does not establish field performance or physical causality.

Reproduce the synthetic estimator tests with the project-local Python and `-m pytest tests/test_baselines.py`. The machine-readable candidate definitions live in naval_benchmark/baselines.py.

The isolated environment is reproducible with `python -m pip install -r docs/benchmark-requirements.txt` on CPython 3.13.11. The exact dependency versions are pinned in that file. `select_candidate` implements the complete-grid and tie rules and rejects non-finite scores.

A bounded single-thread synthetic timing run used 1,500 training rows and 300 prediction rows, one first-grid configuration per family. B0 through B4 took 0.001, 0.001, 0.001, 0.009 and 0.009 seconds, B5 took 2.388 seconds and B6 took 0.713 seconds. These timings exclude benchmark orchestration and use smaller inputs than the official folds. A defensible 588-validation plus 147-final-run estimate cannot be derived from this sample because forest scaling and other grid configurations were not measured. Measure representative full-size synthetic candidates before authorising a budget decision. No official model fitting occurred.
