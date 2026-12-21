# Naval Predictive Maintenance Project

## Final closure authority - 22 December 2026

The human-approved permanent closure supersedes the historical roadmap and
authorization gates below. Final title: **Physics-Informed Degradation and Sensor
Fault Estimation for Marine Propulsion Systems: A Computational Engineering Study**.
The bounded synthetic compressor inverse and final communication are authorized.
See `docs/final/closure.md` for the concluded scope and cancelled work. Retain
historical instructions below as context; they do not authorize further research.
Preserve existing data, experiments and unrelated local changes. Do not push or
publish externally without explicit human approval.

## Project Objective

Develop a physically grounded equipment-health monitoring and diagnostic system combining mathematical modelling, simulated or recorded sensor telemetry, statistical diagnostics and technician maintenance information.

## Current Project Status

The existing repository is a preliminary prototype undergoing architectural reassessment.

The current implementation must be audited before redevelopment begins.

Existing components may be retained where technically justified. Existing functionality must not be assumed correct solely because it is described in the README.

## Technical Direction

- MATLAB for physical system modelling and numerical simulation.
- Python for data processing, statistical diagnostics and integration.
- Physics-based residual generation and statistical fault detection.
- Explicit uncertainty estimation.
- FreeCAD for mechanical visualisation where technically relevant.
- Reproducible experiments and benchmark comparisons.

## Scientific Constraints

- Equipment health estimation must not be represented as validated remaining useful life prediction without appropriate degradation data and methodology.
- SHAP feature attribution must not be represented as proof of physical causality.
- Simulated telemetry must not be described as live physical sensor measurements.
- Arbitrary confidence scores and failure probabilities must not be presented as calibrated estimates.
- Digital twin claims must accurately reflect the implemented physical model and its relationship to the monitored system.
- Preserve existing experimental results and distinguish them from future experiments.

## Current Authorised Scope

Phase M2 primary study and M2.8 closure are complete. Preserve the frozen experiments, registry, partitions and scientific objectives. Secondary feature-policy ablations remain deferred. M3 implementation requires new human engineering authorisation following docs/m3-readiness.md. Existing artifacts may be audited without additional fitting.

Preserve the migration branch, original dataset, original workspace, preservation backup, frozen protocol, existing M3.2 framework and legacy source. Fit statistical estimators and preprocessing on training rows only within the authorised stage. Do not implement or calibrate physical simulation, publish, push, merge, rewrite history, create remote tags or open pull requests.

## Future Development

Propose an incremental redevelopment strategy after completing the initial audit.

Prioritise scientific validity and reproducibility over dashboard appearance or feature count.
