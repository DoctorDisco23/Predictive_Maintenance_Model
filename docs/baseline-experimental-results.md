# M2.7 frozen statistical reference study

The primary study completed 588 validation candidates and 147 selected final-test fits. Each family was selected independently within each of 21 folds using the frozen range-normalised validation objective. Training partitions were retained for final evaluation. No validation rows were added to training. Seeds, feature policy Published and candidate grids were frozen before test outcomes were examined.

## Primary findings

The table uses pooled test predictions within each listed protocol. MAEs are in dimensionless coefficient units. Joint success requires both absolute errors to be at most 0.001.

| Protocol | Lowest pooled normalised objective family | Compressor MAE | Turbine MAE | Joint success |
| --- | --- | ---: | ---: | ---: |
| Random row | B3 polynomial ridge | 0.0000884552 | 0.0000972418 | 1.0000 |
| Condition pair | B3 polynomial ridge | 0.0000935771 | 0.0000988831 | 1.0000 |
| Operating point | B0 training mean | 0.0127451 | 0.0065000 | 0.003017 |

In ascending pooled normalised objective, random-row and condition-pair rankings were B3, B5, B6, B4, B1, B2, B0. Operating-point rankings were B0, B2, B6, B5, B4, B1, B3. These are descriptive rankings within separate tasks. They supply no universal ordering across protocols.

B3 also had the lowest objective in each blocked scenario. Its compressor/turbine MAEs were 0.00010937/0.00011176 for compressor interior, 0.00065594/0.00028396 for compressor low, 0.00010089/0.00010639 for turbine interior, 0.00023982/0.00025897 for turbine low, 0.00007752/0.00009285 for joint interior and 0.00013598/0.00014648 for joint low. Low-boundary extrapolation increased error in the axis cases. Each scenario is reported separately because their test regions overlap.

Strong coefficient-space interpolation did not translate into transfer across unseen operating points. Across all final results the largest observed absolute error was 0.401424 for B1 at 3 knots. B3 reached 0.194898 at 27 knots and 0.162428 at 3 knots. The predictions were retained without clipping. These failures motivate investigating operating-condition representation and physical constraints, but do not establish that physics-informed estimation will improve performance.

## Evidence and aggregation

Run the standalone analysis command from the repository root:

```powershell
.\.venv\validation\Scripts\python.exe -B scripts/m27_analysis.py
```

Full-precision fold-level metrics, target-specific RMSE, maximum error, signed bias, R-squared, normalised MAE, grid-step errors, range violations, joint success, sample counts, per-speed metrics and validation metrics are retained in artifacts/m27-analysis/fold-results.json. summaries.json contains pooled scores, macro and worst fold/regime diagnostics, and separate interior/boundary operating-point summaries. Blocked results remain separate scenarios. PNG and SVG figures include condition-grid structure, protocol-specific normalised errors, per-family reference-versus-prediction panels, error by speed, residual distributions, coefficient-space heatmaps, joint success and cost/accuracy. Source artifacts remain under artifacts/m27-validation and artifacts/m27-final.

No conventional IID confidence interval or significance test is justified by this deterministic grid. Fold and regime spread describe sensitivity to this design. Error heatmaps average across the nine held-out operating-point tests for each coefficient pair. The underlying observations are simulated steady states with no operational fleet evidence, physical failure endpoints, temporal degradation trajectories, validated RUL or direct CPP fault labels. Statistical attribution and error patterns do not establish physical causality. The asymmetric operating-point validation scheme limits interpretation of comparisons at different speeds.

## Runtime and limitations

Validation consumed 996.530 seconds. Final execution consumed 224.443 seconds, for 1220.973 cumulative seconds and 9579.027 seconds remaining from the approved 10800-second allowance. Synthetic timing sampled random-target workloads at the largest training dimensions. Actual fits used varying, often smaller folds and structured simulator responses. The observed timings establish that the synthetic extrapolation was conservative here. The relative contributions of size, target structure, configuration choice and machine conditions were not isolated experimentally, so no single causal explanation is established.

Secondary fixed-hyperparameter feature-policy ablations are deferred. No alternate feature policies or post-test tuning were used in the primary study. The result is a statistical simulator benchmark with open unit-scale and dataset licence questions, as documented in dataset-provenance.md.

Validation origin revision is 7dafc9ad84d676355332c2c90bb8203519316487. Registry SHA-256 is 6080110211d4ff40987692d2ef4b7927ee811cf07d525f61c5bc94745ed3cf29, preserved in e38bc656970415be5bccc6c1db8dfdbf7225d94f. Final implementation revision is 6a4c03a44e54902e6301a8b09feb1f263f50ea25. The continuation manifest binds these identities separately and original budget records remain unchanged.
