# Synthetic compressor estimation demonstrator

This is the final bounded research demonstrator. Base MATLAB R2024a is the
verified environment; no additional toolbox, Python process, dataset or network
access is required. Run from the repository root:

```matlab
addpath('matlab/final_demo');
results = run_demo('outputs/my-final-demo-01');
```

Use a **new output directory** every time. The function writes `results.json`,
`metrics.csv` and `estimation.png`. All input arrays and perturbations are included
in JSON; undefined estimates become JSON null. The reference run is preserved at
[`docs/final/evidence/demo`](../../docs/final/evidence/demo/).

For a shell invocation:

```powershell
& 'C:\Program Files\MATLAB\R2024a\bin\matlab.exe' -batch "addpath('matlab/final_demo'); run_demo('outputs/my-final-demo-01');"
```

The five prescribed cases are nominal, efficiency loss only, outlet sensor bias
only, both, and insufficient excitation. Each has 12 synthetic observations.
They are independent steady states, **not a degradation time series**. Efficiency
and bias are assumed constant across the observation window. The noise sequence
is fixed at bounded +/-0.2 K; it is not random sampling or a calibrated sensor
specification. No detection threshold or automatic fault classification is claimed.

## Equations and estimator

For exact known inlet total temperature T1, absolute total pressure ratio r and
constant known gamma, define `q = T1*(r^((gamma-1)/gamma)-1)` in kelvin.
The inherited compressor model gives `T2physical = T1 + q/eta`. The observation
model is `T2measured = T2physical + b + e`, where b is an additive outlet
temperature bias in kelvin. Fit `[q, 1]*[1/eta; b] = T2measured-T1` by unweighted
linear least squares. Column scaling improves numerical units without changing
the minimizer. This is a batch algebraic estimator, not a Kalman filter.

Efficiency loss is the absolute difference `eta_reference-eta_estimated`;
reference eta is 0.8 and the degraded synthetic eta is 0.76 (0.04 absolute,
5% relative loss). It is not either UCI condition multiplier. Only compressor
outlet temperature is reconstructed as a physical state; no full plant state is
estimated. The forward generator reuses `compressor_reference` and the unchanged
Level 1A component equations. The inverse is separately written in closed form.

The two unknowns are identifiable only if q varies. A repeated pressure ratio
with constant T1 produces a rank-one matrix. In that case the demonstrator
returns undefined parameters rather than a misleading unique decomposition.
The SVD rank cutoff is `1e-10*smax` on the column-scaled design matrix; this is
a numerical criterion, not a physically justified uncertainty or detection limit.
Weak excitation can still amplify noise despite passing that rank check.
Out-of-domain efficiency estimates are retained and flagged, without clipping.

## Metrics and baselines

Outputs include absolute efficiency/bias errors, physical-temperature RMSE,
measurement-reconstruction RMSE, singular values and condition number. Three
transparent references use the same observations: fixed nominal/no bias,
efficiency-only least squares, and bias-only least squares with nominal
efficiency. These are **in-window fits**, with different parameter counts;
lower reconstruction error is not independent predictive validation. There is no
held-out field case. Good fit alone cannot establish correct fault separation.

## Focused verification

```matlab
addpath('matlab/final_demo');
r = runtests('matlab/final_demo/tests');
assert(numel(r)==3); assertSuccess(r);
```

Tests use a tractable independent hand case (gamma=1.5, ratios 1/8/27), rank
failure and invalid observation dimensions. See the final closure record for
actual execution results. Existing component tests are historical evidence and
are not rerun as part of closure. No additional scenarios or estimator extensions
are required for this completed computational study.
