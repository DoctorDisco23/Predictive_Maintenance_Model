# UCI 316 experimental protocol

**Protocol version 1.0.0.** This protocol evaluates static estimation of the simulator's compressor and turbine flow-capacity coefficients. UCI 316 is a deterministic factorial grid with one steady-state row at each combination of operating point and coefficient pair. The grid provides no independent vessel histories, replicated physical observations, elapsed degradation times or failure endpoints. [Dataset provenance](dataset-provenance.md)

## Research questions and split definitions

Let $i$ be the one-based row number in the verified payload, $o_i=(lp_i,v_i)$ the operating point, and $q_i=(1000k_{Mc,i},1000k_{Mt,i})$ the exact integer-thousandth condition pair. The row ID is scoped to the official payload SHA-256 `de0ea69da1efaab8b9655ffed828547d10dd68c1fb8c6e0163e6a988def393a6`. Each fold partitions the row IDs into training, validation, test and explicitly unused sets. Each of the first three sets must be nonempty.

**A. Random row interpolation, `random-row`.** Use seed 316 and rank all row IDs by the SHA-256 rule below. For $N=11934$, assign the first $\lfloor 0.70N \rfloor$ rows to training, the next $\lfloor 0.15N \rfloor$ to validation, and the remainder to test. This gives a conventional interpolation reference. Adjacent coefficient levels and other rows of the same condition pair or operating point can appear in training, so this split alone cannot establish generalisation to an unseen regime or region.

**B. Unseen operating point, `operating-point`.** Test the complete slice $o_i=o_j$ for each of the nine operating points, ordered by speed. Use the complete next-higher slice for validation, except for test speeds 24 kn and 27 kn, which use 21 kn and 3 kn respectively. Train on the other seven slices. In particular, 24 kn keeps both a lower training point and the 27 kn training point. The seven interior test speeds interpolate between retained training speeds. The 3 and 27 kn tests extrapolate beyond the training speeds. Report these two categories separately.

**C. Unseen coefficient pairs, `condition-pair`.** With seed 316, rank the 1,326 unique integer pairs and assign zero-based rank $r$ to bucket $r \bmod 5$. In fold $j$, test bucket $j$, validate on bucket $(j+1)\bmod 5$, and train on the other three. All nine observations of a pair are assigned together. Neighbouring pairs and familiar operating points may still be present. The task measures transfer to unseen combinations within the simulator grid.

The rank for A and C is the ascending lexicographic order of the SHA-256 digest of the ASCII string `1.0.0:<protocol>:<seed>:<key>`. The key is the decimal row ID for A and the two comma-separated integer coefficients for C. Ties sort by the integer key tuple. Seeds are explicit unsigned 64-bit integers. Seed 316 is the preregistered benchmark choice and was chosen from the dataset ID before any fitting. Membership is emitted in ascending row-ID order. Only protocol A partitions individual rows.

**D. Unseen degradation region, `blocked-region`.** Use the six inclusive rectangles below, with intervals expressed in integer thousandths. For each fold, the test and validation rectangles include all speeds. Expand each rectangle by one step in each coordinate, clipped implicitly by the verified dataset domain. A row inside either expanded rectangle but outside both evaluation rectangles is unused. All other rows train. Thus no training point lies within one grid step in Chebyshev distance of either evaluation rectangle, and neither validation nor its labels enter the test rectangle or its buffer.

| Fold | Test `kMc` × `kMt` | Validation `kMc` × `kMt` | Test interpretation |
| --- | --- | --- | --- |
| `compressor-interior` | 970–979 × 975–1000 | 985–994 × 975–1000 | Interior compressor slab |
| `compressor-low` | 950–959 × 975–1000 | 961–970 × 975–1000 | Compressor-axis extrapolation |
| `turbine-interior` | 950–1000 × 985–989 | 950–1000 × 992–996 | Interior turbine slab |
| `turbine-low` | 950–1000 × 975–979 | 950–1000 × 981–985 | Turbine-axis extrapolation |
| `joint-interior` | 970–979 × 985–989 | 985–994 × 992–996 | Interior joint rectangle |
| `joint-low` | 950–959 × 975–979 | 961–970 × 981–985 | Severe joint corner |

The active axes use ten compressor levels or five turbine levels, about one fifth of each axis. This gives comparable relative widths and enough rows at every speed. The severe bands stress extrapolation toward lower multipliers. The severe joint corner removes their co-occurrence even though each marginal axis can retain low levels elsewhere in the training set. Its name describes a joint extrapolation stress test and does not imply that every test point lies outside the training convex hull. Validation has the same shape as test in each fold, with disjoint coordinates. The one-step gap removes immediate neighbours without turning the interior blocks into axis-boundary cases. These choices are based on grid geometry and have no maintenance-threshold interpretation.

## Leakage controls

- Verify the payload hash before generation or validation. A row ID refers to this exact file order. Canonical regeneration checks exact fold membership, partition counts, sorted IDs, coverage, and metadata. Every row belongs to exactly one partition per fold.
- Validation and test are entire operating points in B, entire condition pairs in C, and complete rectangles in D. The one-step buffers in D count as unused. A–C have no unused rows.
- Model inputs must come from schema-designated predictors. The manifest contains target-derived grouping metadata and row IDs for partition assignment. Never expose those items, targets, or transformations of them to the estimator as features.
- Fit imputation, scaling, normalisation, feature selection, and all other data-dependent transformations on training rows only. Apply the fitted transformations to validation and test. Select hyperparameters and model variants using training and validation only. Keep test rows and unused rows out of all fitting and selection. Freeze the pipeline before computing test metrics.
- A row may have different roles in separate folds. Keep the fit and selection state isolated per fold. Blocked test rectangles can overlap across scenarios, so they do not provide independent performance replicates. Test results remain evaluation outputs even when their rows are training rows in a different fold.

## Predeclared feature policies

Select ordered subsets of the canonical predictors. For this release, the schema designates lever setting `lp` and ship speed `v` as operating context.

| Policy | Predictor set | Rationale |
| --- | --- | --- |
| Published | All 16 predictors | Reference using the official feature set |
| Without constants | Published minus `T1`, `P1` (14) | Assess a policy without channels constant in this simulator release |
| Without propeller duplicate | Published minus `Tp` (15) | Retain a fixed representative of the identical `Ts`/`Tp` pair |
| Context-aware | Published minus `T1`, `P1`, `Tp`, and `lp` (12) | Retain speed as the representative of the one-to-one operating context |
| Context-excluded | Context-aware minus `v` (11) | Measure sensitivity to explicit operating context while retaining other channels that can still encode speed indirectly |

These are fixed ablations, not edits to the preserved dataset. Exact equality on this grid does not establish physical redundancy or justify removing a sensor from a real propulsion plant.

## Metrics and reporting

For each target separately, let $y_i$ be the true coefficient, $\hat y_i$ its estimate, $e_i=\hat y_i-y_i$, and $n$ the number of test observations in the reporting group. Use the raw continuous estimates. Report the following measures in coefficient units unless otherwise stated.

| Metric | Definition |
| --- | --- |
| MAE | $\sum_i \lvert e_i\rvert/n$ |
| RMSE | $\sqrt{\sum_i e_i^2/n}$ |
| Maximum absolute error | $\max_i \lvert e_i\rvert$ |
| Mean signed error (bias) | $\sum_i e_i/n$. Positive means overestimation of the coefficient. |
| $R^2$ | $1-\sum_i e_i^2/\sum_i(y_i-\bar y)^2$, with the mean taken within the reporting group. It may be negative and depends on target variance. |
| Range-normalised MAE | MAE divided by 0.050 for `kMc` (0.950–1.000) or 0.025 for `kMt` (0.975–1.000). Use these fixed published spans for all groups. |
| Absolute error in grid steps | $\lvert e_i\rvert/0.001$. Report the mean and maximum of these continuous values. |

Also report **joint one-step success**, the fraction of test rows where both $\lvert e_{Mc,i}\rvert\le 0.001$ and $\lvert e_{Mt,i}\rvert\le 0.001$. This inclusive criterion uses the sampling resolution. It has no validated maintenance interpretation and sets no model acceptance threshold.

Report test counts and metrics per fold and per operating speed within each fold. For A and C, pool test predictions within each protocol before computing an overall metric. For B, also pool separately across the seven interior and two boundary tests. For D, report each scenario separately because the six test sets can overlap and answer different questions. For each reported collection, provide the unweighted macro average across the constituent folds and the worst fold. Within a fold, also report unweighted macro averages and worst regimes across represented speeds. Worst means largest error, largest absolute bias (report its sign), or smallest success or $R^2$. Compute pooled RMSE and $R^2$ from pooled predictions rather than averaging subgroup values.

Mark empty groups and undefined $R^2$ values as `NA` with a reason and count. $R^2$ is undefined for fewer than two rows or zero target variance. Exclude undefined values from the corresponding macro or worst-group calculation and report the number of contributing groups. A non-finite prediction is an evaluation failure. Do not silently discard it or report partial metrics. Fold spread describes sensitivity to this grid design and is not an estimate of field uncertainty.

## Reproduce the manifests

From the repository root in PowerShell, use the validated [project-local environment](data-foundation.md) and an empty output directory. Each manifest records the version, seed when applicable, dataset digest, fold configurations, sorted row IDs, counts, and operating-point and coefficient coverage.

```powershell
$python = ".\.venv\validation\Scripts\python.exe"
$out = Join-Path ".venv" ("m24-manifests-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory $out | Out-Null
foreach ($protocol in @("random-row", "operating-point", "condition-pair", "blocked-region")) {
    $manifest = Join-Path $out "$protocol.json"
    $seedArgs = @()
    if ($protocol -in @("random-row", "condition-pair")) { $seedArgs = @("--seed", "316") }
    & $python -B -m naval_data.splits generate navalplantmaintenance.csv $protocol $manifest @seedArgs
    if ($LASTEXITCODE) { throw "Manifest generation failed for $protocol" }
    & $python -B -m naval_data.splits validate navalplantmaintenance.csv $manifest
    if ($LASTEXITCODE) { throw "Manifest validation failed for $protocol" }
}
```

All 21 folds validated in M2.4. Python 3.13.11 and the existing local dependencies ran 54 dataset tests (19 existing and 35 partition tests) and 32 existing M3.2 tests. All passed with zero failures, skips or reported test warnings. Use the two test commands in the [validation record](data-foundation.md).

| Protocol and folds | Train | Validation | Test | Unused |
| --- | ---: | ---: | ---: | ---: |
| Random row | 8,353 | 1,790 | 1,791 | 0 |
| Operating point, each of 3, 6, 9, 12, 15, 18, 21, 24 and 27 kn | 9,282 | 1,326 | 1,326 | 0 |
| Condition pair, bucket 0 | 7,155 | 2,385 | 2,394 | 0 |
| Condition pair, each of buckets 1, 2 and 3 | 7,164 | 2,385 | 2,385 | 0 |
| Condition pair, bucket 4 | 7,155 | 2,394 | 2,385 | 0 |
| Compressor interior | 6,318 | 2,340 | 2,340 | 936 |
| Compressor low | 6,786 | 2,340 | 2,340 | 468 |
| Turbine interior | 5,508 | 2,295 | 2,295 | 1,836 |
| Turbine low | 6,426 | 2,295 | 2,295 | 918 |
| Joint interior | 10,422 | 450 | 450 | 612 |
| Joint low | 10,593 | 450 | 450 | 441 |

## Limits on claims

These partitions address selected forms of leakage and distribution shift within one simulator and one grid. They provide no evidence of field fault detection, temporal degradation, calibrated uncertainty or failure risk, or remaining useful life. This milestone generated and verified partitions only. It produced no benchmark estimates or model rankings.
