# Naval Predictive Maintenance Project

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

M2.2–M2.3 only. Verify the migration baseline, create the local data foundation branch, document the verified dataset provenance, implement and test the shared schema, loader and profiler, and run the existing M3.2 tests in an isolated project-local environment. Record validation results and create local milestone commits.

Preserve the migration branch, original dataset, original workspace, preservation backup, existing M3.2 assertions and legacy source. Install minimal dependencies only in the project-local environment, with approval where required. Do not train models, implement physical simulation or prognostics, change the demonstrations, publish, push, merge, rewrite history, create remote tags or open pull requests. Subsequent milestones require explicit authorisation.

## Future Development

Propose an incremental redevelopment strategy after completing the initial audit.

Prioritise scientific validity and reproducibility over dashboard appearance or feature count.
