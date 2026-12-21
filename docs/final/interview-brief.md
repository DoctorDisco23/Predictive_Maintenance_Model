# Technical interview preparation

## Explain the project in 60 seconds

I completed two separate computational investigations. A frozen UCI simulated
naval-propulsion benchmark estimated two condition coefficients accurately within
the coefficient grid but generalized poorly to unseen operating points. A small
MATLAB compressor demonstrator then showed how known physics and operating-point
variation can separate a constant efficiency loss from a constant outlet sensor
bias under explicit synthetic assumptions. It also refuses unique estimates
when those faults are structurally confounded. Neither study validates machinery
diagnosis or remaining useful life.

## Derive these independently

1. For calorically perfect gas, combine the isentropic relation
   `T2s/T1=(p2/p1)^((gamma-1)/gamma)` with compressor efficiency
   `eta=(T2s-T1)/(T2-T1)`. Obtain `T2=T1+q/eta` and specific work
   `w=cp*(T2-T1)` in J/kg. Explain why total states and absolute K/Pa matter.
2. Add a sensor offset: `y-T1=q*a+b+e`, `a=1/eta`. Write the design matrix,
   least-squares objective and normal equations, but explain why code uses
   backslash rather than explicitly inverting `A'*A`. Column scaling is a
   numerical change of variables; it does not supply missing information.
3. Show `det(A'*A)=n*sum((q-mean(q)).^2)` for unscaled `A=[q,ones(n,1)]`.
   Constant q gives rank one. For any chosen a, `b=mean(y-T1)-q*a`
   has the same fitted mean: efficiency and bias cannot be uniquely separated.
4. Derive `dT2/deta=-q/eta^2`. Efficiency loss increases outlet temperature
   at fixed pressure ratio. Bias shifts measurements additively; variation of q
   changes the efficiency signature. This is conditional physical reasoning,
   not proof of real fault causality.
5. If independent equal-variance zero-mean errors were justified,
   `Cov(beta_hat)=sigma^2*(A'*A)^(-1)` and the efficiency variance follows the
   derivative `deta/da=-1/a^2`. These assumptions are **not validated here**;
   no confidence interval or fault probability is reported.
6. Distinguish absolute efficiency loss .04 from relative loss .04/.8=5%.
   Explain why neither is a UCI airflow/map condition coefficient, a percentage
   loss of shaft power or a fraction of remaining life.

## Estimator design and failure cases

This is an algebraic batch parameter estimator plus conditional outlet-state
reconstruction. There is no state transition model or recursive filter. Inlet
temperature, pressure ratio and gamma are treated as exact; all residual error
is assigned to outlet temperature. Errors in q create an errors-in-variables
problem and can bias estimates. Unknown gamma can trade off against efficiency.
A constant bias assumption fails for drifting, multiplicative or intermittent
sensors. Efficiency varying within a window violates the model. Narrow q ranges
amplify noise; exact rank is insufficient for practical identifiability.

Observability usually concerns recovery of dynamic states from outputs and a
state-space model. This demonstrator instead checks static parameter
identifiability by design-matrix rank. The earlier coupled Level 1A example had
22 unknowns and rank 16, hence at least six unidentified directions; fixing
parameters made its 13 synthetic states locally full rank. Neither establishes
global uniqueness or field observability. Scaling affects condition numbers,
so quote the matrix definition and rank threshold with any numeric result.

The code flags invalid efficiencies and does not clip them into plausibility.
The rank-failure case returns undefined eta/bias even if a measured temperature
can be fitted. A low reconstruction residual is therefore insufficient evidence
for correct diagnosis. There is no automatic nominal/degradation/bias class
decision; case labels describe the injected synthetic truth.

## Explain the experimental evidence

- UCI: 11,934 static simulated rows, 16 published predictors, two targets; nine
  operating points, 51 compressor levels and 26 turbine levels. No timestamps,
  failure endpoints or real-sensor validation.
- Random rows and condition-pair holdout mainly test interpolation. Blocked
  regions test removed contiguous coefficient regions. Operating-point holdout
  asks a different transfer question. Overlapping blocked scenarios remain
  separate; fold spread is not an IID confidence interval.
- Seven frozen estimator families; 588 validation fits and 147 final fits over
  21 folds. Preprocessing used training rows only. Per-fold validation chose
  configurations; no post-test tuning or validation-to-training refit.
- Polynomial ridge: compressor/turbine MAE about 8.85e-5/9.72e-5 for random
  rows; mean baseline wins pooled operating-point ranking at .0127451/.0065.
  State both outcomes. Do not claim a generally successful field model.
- MATLAB: fixed 12-observation windows, same-law synthetic truth and inverse,
  bounded fixed perturbations. Report parameter errors and physical-state RMSE
  alongside in-window measurement fits. Different baseline parameter counts
  explain why fit quality alone is not a fair generalization comparison.

## Questions you must answer without memorized terminology

Why can a biased sensor imitate degradation at one operating point? Which
additional information breaks the ambiguity? What happens if inlet temperature
is biased? Why is gamma known here? Why does cp cancel from the temperature
estimator? What would be required before claiming absolute compressor power?
Why can a shared Celsius offset preserve observed temperature rise but change
inferred efficiency? What is the difference between an identity check, synthetic
recovery and independent physical validation? Why does SHAP not prove causality?
Why can polynomial interpolation be excellent and extrapolation fail badly?
Why are static simulator records insufficient for RUL or calibrated reliability?

Be candid about implementation ownership: the final closure added a small
least-squares inverse; earlier code supplied the compressor reference and
physical-consistency calculations. Be able to reproduce the hand test with
gamma=1.5, ratios 1/8/27, eta=.8 and b=7 K, giving observations
307/682/1057 K. Read the code and derive every transformation above before
presenting the study as your own independently understood engineering work.
