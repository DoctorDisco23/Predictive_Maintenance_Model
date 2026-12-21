# Research direction and validation

> Historical roadmap, superseded by the permanent closure approved on
> 22 December 2026. All remaining speculative milestones are cancelled.
> See [final closure](final/closure.md) and the [final README](../README.md).
> The scientific evidence below is preserved; proposed future work is inactive.

## Problem statement

Estimate propulsion component condition across operating regimes and assess whether model residuals can help diagnose faults. Static records support an initial condition-estimation study. Prognostics require separate evidence that includes time and failure or censoring information.

## Current implementation

The M2.7 primary statistical study completed all 588 validation candidates and 147 frozen final-test fits. The [results report](baseline-experimental-results.md) documents strong coefficient-grid interpolation and weak unseen-operating-point transfer, including unfavorable results. Secondary feature-policy ablations are deferred. M2.8 audited the preserved evidence and completed [phase reproduction](m2-reproduction.md), the [artifact inventory](m2-artifact-inventory.json) and [M3 readiness assessment](m3-readiness.md). M3 implementation awaits explicit human engineering review. The [execution checkpoint](execution-checkpoint.md) records identities, budget consumption, tests and evidence locations.

The benchmark engine supports synthetic evaluation and official dry runs under the [frozen protocol](experimental-protocol.md). The [execution log](m2-execution-log.md) records subsequent milestone gates.

The legacy Python code defines a compressor condition regressor using 16 inputs, a random row split and SHAP feature attribution. It also contains maintenance-text parsing, rule-based sensor mapping and a terminal demonstration. SHAP describes the model's attribution for a prediction. The dashboard generates demonstration telemetry locally. M3.2 contains a provisional parameter configuration and schema, unit and provenance validation code with tests. M1.3 checked source and data integrity by inspection and hashes.

M2.1 identified the preserved data as UCI 316 by matching the official payload's SHA-256. M2.2 added the canonical schema, strict-by-default loader and grid profiler. M2.3 executed the existing M3.2 tests. See the [validation record](data-foundation.md) for the scope and results. Legacy benchmark claims remain unverified.

M2.4 froze the [experimental protocol](experimental-protocol.md) at version 1.0.0 and verified all 21 generated folds. It specifies holdout geometry, the separation of training and validation, feature policies, and coefficient-level metrics before any fitting.

## Technical decisions

- Keep file-order metadata in one executable schema and derive predictor, target and operating-context selections from it. Retain the source numeric scale because several published units remain ambiguous.
- Hash the bytes read for parsing. Keep generic field validation independent of the profiler's comparison with the complete official grid.
- Keep dataset infrastructure independent of the research parameter package. It uses the Python standard library, and the runtime test dependencies are isolated locally.
- Bind split manifests to the verified payload hash and one-based row IDs. Regenerate canonical partitions to verify membership and coverage. Compare structured holdouts separately because they test distinct generalisation tasks.

## Proposed architecture

Use MATLAB for the propulsion plant model and Python for input handling, residual analysis, diagnostics and experiment reporting. Start with specified operating inputs and a steady-state comparison. Calculate each residual as the observed channel value minus the predicted value at the same operating condition and in matching units. This makes channel discrepancies available for testing while keeping sensor error, model mismatch and fault hypotheses open. Technician notes can supply diagnostic context. Add dynamic modelling, uncertainty estimation or synchronisation only when their data and validation requirements can be met.

## Roadmap and validation gates

1. After separate authorisation, implement benchmark orchestration using the frozen protocol, preserve training-only preprocessing, and use validation for model selection. Prespecify comparison methods before fitting. Resolve the conflicting licence notices before relying on commercial redistribution permission, and clarify units before physical conversion.
2. Specify the physical model's boundary, states, assumptions and parameter sources. Check dimensional consistency, conservation balances and limiting cases. Compare steady-state outputs with independently justified references.
3. Evaluate residual diagnostics under healthy variation, model mismatch, noise and defined faults. Report false alarms and missed detections on independent cases. Use suitable held-out evidence before claiming calibrated probabilities or uncertainties.
4. Consider prognosis only after acquiring suitable time-indexed degradation records and failure or censoring information. Assess synchronisation separately against timestamped physical telemetry and explicit update and latency requirements.

Keep provisional assumptions traceable to the M3.2 configuration. Record input hashes, configurations, splits, seeds and software versions for future experiments, and label simulation and physical validation results separately.

## Level 1A decision update ? 21 December 2026

The human-authorised [restricted formulation and identifiability assessment](m3-level1a-spec-v1.md) is complete with synthetic mathematical verification only. Its decision register records L1A-D1 through D6. The candidate coupled model is underdetermined; the recommended next boundary is a conditional compressor reference/residual calculation. Level 1B requires new human authorisation and independent physical references. No physical plant calibration or benchmark rerun occurred. [Verification evidence](m3-level1a-evidence-v1.json) records actual results.

## Level 1B conditional capability ? 21 December 2026

The authorised [compressor reference and residual model](m3-level1b-results-v1.md) is executable with editable synthetic parameters and six-panel plots. It reuses unchanged Level 1A equations and suppresses residuals for unverified or same-observation efficiency provenance. Conditional synthetic acceptance passed; physical validation remains blocked on independent references and station/property evidence. [Evidence](m3-level1b-evidence-v1.json): 7 new + 23 existing MATLAB tests and 128 Python tests passed. No Level 1C work or fitting occurred.
