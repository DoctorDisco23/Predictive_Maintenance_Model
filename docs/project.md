# Research direction and validation

## Problem statement

Estimate propulsion component condition across operating regimes and assess whether model residuals can help diagnose faults. Static records support an initial condition-estimation study. Prognostics require separate evidence that includes time and failure or censoring information.

## Current implementation

The legacy Python code defines a compressor condition regressor using 16 inputs, a random row split and SHAP feature attribution. It also contains maintenance-text parsing, rule-based sensor mapping and a terminal demonstration. SHAP describes the model's attribution for a prediction. The dashboard generates demonstration telemetry locally. M3.2 contains a provisional parameter configuration and schema, unit and provenance validation code with tests. M1.3 checked source and data integrity by inspection and hashes.

M2.1 identified the preserved data as UCI 316 by matching the official payload's SHA-256. M2.2 added the canonical schema, strict-by-default loader and grid profiler. M2.3 executed the existing M3.2 tests. See the [validation record](data-foundation.md) for the scope and results. Legacy benchmark claims remain unverified.

## Technical decisions

- Keep file-order metadata in one executable schema and derive predictor, target and operating-context selections from it. Retain the source numeric scale because several published units remain ambiguous.
- Hash the bytes read for parsing. Keep generic field validation independent of the profiler's comparison with the complete official grid.
- Keep dataset infrastructure independent of the research parameter package. It uses the Python standard library, and the runtime test dependencies are isolated locally.

## Proposed architecture

Use MATLAB for the propulsion plant model and Python for input handling, residual analysis, diagnostics and experiment reporting. Start with specified operating inputs and a steady-state comparison. Calculate each residual as the observed channel value minus the predicted value at the same operating condition and in matching units. This makes channel discrepancies available for testing while keeping sensor error, model mismatch and fault hypotheses open. Technician notes can supply diagnostic context. Add dynamic modelling, uncertainty estimation or synchronisation only when their data and validation requirements can be met.

## Roadmap and validation gates

1. Freeze the benchmark protocol with operating-point holdout, condition-pair holdout, and contiguous blocked degradation-region holdout. Fit preprocessing and select models within each training split. Prespecify baseline methods and report coefficient-level errors by operating point and condition region. Resolve the conflicting licence notices before relying on commercial redistribution permission, and clarify units before physical conversion.
2. Specify the physical model's boundary, states, assumptions and parameter sources. Check dimensional consistency, conservation balances and limiting cases. Compare steady-state outputs with independently justified references.
3. Evaluate residual diagnostics under healthy variation, model mismatch, noise and defined faults. Report false alarms and missed detections on independent cases. Use suitable held-out evidence before claiming calibrated probabilities or uncertainties.
4. Consider prognosis only after acquiring suitable time-indexed degradation records and failure or censoring information. Assess synchronisation separately against timestamped physical telemetry and explicit update and latency requirements.

Keep provisional assumptions traceable to the M3.2 configuration. Record input hashes, configurations, splits, seeds and software versions for future experiments, and label simulation and physical validation results separately.
