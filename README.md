# Physics-Informed Degradation and Sensor Fault Estimation for Marine Propulsion Systems: A Computational Engineering Study

An undergraduate computational engineering research demonstrator examining how operating-point variation can distinguish compressor efficiency loss from temperature-sensor bias. **Project concluded.** Two complementary investigations are presented separately: a completed UCI simulator-coefficient benchmark and a bounded synthetic compressor estimation experiment.

![Two separate research investigations](docs/final/figures/architecture.png)

## Run the MATLAB demonstration

From the repository root in **base MATLAB R2024a** (no extra toolbox, dataset, Python process or network access):

```matlab
addpath('matlab/final_demo');
results = run_demo('outputs/my-demo-01');
```

Use a **new directory** for each run. Outputs: `results.json`, `metrics.csv` and `estimation.png`. The five cases are nominal, efficiency loss only, sensor bias only, combined fault and insufficient excitation. The last case correctly returns no unique efficiency/bias estimate. See [execution details and equations](matlab/final_demo/README.md) and [preserved reference outputs](docs/final/evidence/demo/).

![Synthetic estimation and identifiability failure](docs/final/evidence/demo/estimation.png)

## Final deliverables

| Deliverable | Location |
| --- | --- |
| Eight-page technical report | [PDF](output/pdf/technical-report.pdf) and [editable source](docs/final/technical-report.md) |
| MATLAB demonstration | [Code and instructions](matlab/final_demo/README.md) |
| Portfolio summary | [Summary, architecture and figures](docs/final/portfolio-summary.md) |
| Technical interview preparation | [Derivations, methodology and failure cases](docs/final/interview-brief.md) |
| Release preparation | [Release notes](docs/final/release-notes.md), [closure record](docs/final/closure.md), [verification](docs/final/verification.json) |

## What the evidence shows

The UCI benchmark uses 11,934 simulated steady-state records, 16 predictors, two condition coefficients, seven model families and frozen splits. Polynomial ridge achieved compressor/turbine MAEs of 0.0000884552/0.0000972418 under random-row splits and 0.0000935771/0.0000988831 under condition-pair holdout. Unseen-operating-point transfer was poor: the training-mean baseline ranked best on pooled normalized objective. The largest observed absolute error was 0.401424 for linear least squares at 3 knots. See the [completed results](docs/baseline-experimental-results.md), [curated full-precision evidence](docs/final/evidence/benchmark-summaries.json) and [frozen reproduction record](docs/m2-reproduction.md). No benchmark fitting was repeated for final closure.

The separate MATLAB experiment fits one constant isentropic efficiency and one constant outlet-temperature sensor bias using an inherited compressor equation. Under prescribed +/-0.2 K perturbations, the four identifiable cases have physical-temperature RMSE 0.094310 K and measurement-reconstruction RMSE 0.158131 K. Constant operating conditions make the two effects unidentifiable. These are synthetic same-law recovery results, not independent predictive validation. The estimated efficiency loss is not either UCI condition coefficient. No pipeline connects the two investigations.

Earlier [physical-consistency findings](docs/m3-level0-results-v1.md), [coupled identifiability evidence](docs/m3-level1a-evidence-v1.json) and [conditional compressor reference](docs/m3-level1b-results-v1.md) remain preserved. Dataset unit/station and licensing ambiguities are recorded in [provenance](docs/dataset-provenance.md).

## Verification and limits

Three focused estimator tests passed and one final five-case reproducibility smoke test passed, including JSON/CSV/PNG reads. The eight-page PDF was rendered and visually checked. See [verification details](docs/final/verification.json), including the initial test-discovery correction. Existing unrelated regression suites and the complete benchmark were not rerun.

The physics experiment assumes exact inlet temperature/pressure ratio/gamma and constant efficiency/bias. It reconstructs one compressor temperature state, not the full plant. Shared forward/inverse physics excludes model mismatch by construction. There is no automatic fault classifier, calibrated confidence, real machinery validation, operational reliability, remaining useful life prediction, commercial readiness or full thermodynamic fidelity claim.

## Repository and release status

All remaining speculative milestones, thermodynamic digital twin work, new ML models, map reconstruction, production APIs, deployment, configuration expansion and dashboard work are cancelled. The [legacy implementation](legacy/README.md) and [parameter framework](research_framework/README.md) are preserved historical material. Historical milestone documents are preserved as evidence; [final closure](docs/final/closure.md) defines the completed scope.

Curated evidence and plots are included under `docs/final/`; original raw experiment files remain in their existing ignored `artifacts/` locations. The source archive does not duplicate every raw prediction. MATLAB reproduction is self-contained. The original pre-closure README working copy is preserved in `docs/final/evidence/root-readme-before-closure.md`.

Final release: [v1.0.0](https://github.com/DoctorDisco23/Predictive_Maintenance_Model/releases/tag/v1.0.0), including the verified source archive and eight-page technical report. The release archive and SHA-256 manifest are generated by `scripts/prepare_final_release.py`.

To regenerate the report in a separate reproduction checkout, use the existing pinned benchmark environment and run `python -B scripts/export_final_report.py` with the generated PDF and architecture destinations absent. The exporter uses matplotlib/Pillow, introduces no new dependency and refuses overwrites.
