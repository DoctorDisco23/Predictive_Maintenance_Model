# Marine Propulsion — Physics-Informed Health Estimation

Status: Active Research and Development

This project studies whether physical constraints can improve estimation of compressor and turbine degradation coefficients in marine gas turbine propulsion systems, particularly at operating points absent from training. The public code is the original predictive maintenance prototype. A substantially revised research architecture is under development separately.

## Research methods and findings

The statistical study used steady-state simulator data and 21 deterministic folds covering random-row splits, held-out degradation-coefficient pairs, held-out operating points, and blocked regions of coefficient space. It compared seven estimator families, from a training-mean baseline and statistical regressors to tree ensembles. Model selection used the validation partitions, with selected configurations evaluated on the corresponding held-out test partitions. The study completed 588 validation executions and 147 final-test executions.

Polynomial ridge regression estimated both degradation coefficients well for random-row and held-out coefficient-pair splits at familiar operating points. On the held-out operating-point tests, transfer degraded sharply and the training-mean baseline had the lowest pooled normalised error. Strong interpolation under familiar conditions gives no assurance of robustness under unfamiliar operating regimes. Whether physically constrained estimation improves that transfer remains an open research question.

Preliminary MATLAB analysis checked thermodynamic consistency under explicit hypotheses for temperature, torque and pressure. Some scenarios produced apparent compressor efficiencies above one. These are conditional outcomes of the assumed units, state definitions and model, and establish no correction to the source data. Temperature and torque conventions, pressure reference and total/static definitions, measurement stations, and access to original component maps remain unresolved.

The dataset contains simulated steady states. Field robustness and temporal prognosis require independent operational evidence, including time-resolved degradation histories and justified failure thresholds.

## Public prototype

- `naval_brain.py` fits a scikit-learn Random Forest to estimate the simulator's compressor degradation coefficient from numerical inputs. Its seeded random-row holdout reports regression R-squared and does not test operating-regime transfer.
- `semantic_test.py` and `MultiModalMapper.py` demonstrate rule-based and fuzzy parsing of maintenance text, including port and starboard keywords and name-based channel lookup. The examples use synthetic technician logs. The public data's port and starboard load columns are identical, so these examples cannot validate side-specific diagnosis.
- `pipeline_test.py` presents the text mapping and model output together using a sample log and a simulator row. The log-derived mapping is report context. The regressor uses the same numerical features regardless of the log.
- SHAP reports contributions to the fitted model's output. Physical causality, fault identification and localisation would require separate evidence. The `engine_demo.py` replay uses artificial timestamps, heuristic risk scores and illustrative time values. They have no calibrated prognostic interpretation.

## Run the public prototype

From the repository root, use a Python environment with the following dependencies. The scripts read the bundled whitespace-delimited `navalplantmaintenance.csv`. The original release is also available through the dataset reference below.

```sh
python -m pip install numpy pandas scikit-learn shap rapidfuzz
python -X utf8 MultiModalMapper.py
python -X utf8 semantic_test.py
```

Run `python -X utf8 naval_brain.py` for the standalone regression demo or `python -X utf8 pipeline_test.py` for the combined report. Both commands fit the legacy forest locally. `python clean_my_data.py` optionally writes a column-labelled `NAVY_DATA_CLEAN.csv`.

## Development roadmap

| Status | Scope |
| --- | --- |
| Complete | Deterministic experiment infrastructure, comparative statistical benchmarking and operating-regime error analysis |
| Preliminary | MATLAB thermodynamic consistency calculations under declared assumptions |
| Ongoing | Source and physical-contract resolution, including units, stations, model inputs and component-map access |
| Planned | Evaluate physically constrained estimators against statistical baselines, quantify uncertainty, integrate engineering visualisation and seek independent validation |

## References and licensing

- Coraddu et al., [Condition Based Maintenance of Naval Propulsion Plants](https://doi.org/10.24432/C5K31K), UCI Machine Learning Repository.
- Coraddu et al., [Machine learning approaches for improving condition-based maintenance of naval propulsion plants](https://eprints.ncl.ac.uk/239577), *Proceedings of the Institution of Mechanical Engineers, Part M*, 230(1), 136–153.

Published CC BY 4.0 dataset listings and the original release's commercial-use restriction conflict. Dataset reuse terms and any rights to simulator code or maps require clarification. This repository has no standalone software licence file.
