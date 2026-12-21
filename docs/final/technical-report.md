# Physics-Informed Degradation and Sensor Fault Estimation for Marine Propulsion Systems: A Computational Engineering Study

Undergraduate computational engineering research demonstrator | Final closure, 22 December 2026

## 1. Problem and engineering motivation

Propulsion maintenance depends on distinguishing a change in machinery behavior from a change in measurement. An elevated compressor outlet temperature could reflect reduced efficiency, sensor bias, operating conditions or model error. A credible computational study must state which explanations its measurements can actually distinguish.

This project contains two complementary investigations. The first is a completed statistical benchmark on the UCI naval-propulsion simulator dataset. It examines estimation of two simulator condition coefficients and transfer across operating points. The second is a deliberately small synthetic compressor estimation experiment. It examines when a known physical relationship can separate efficiency loss from one additive sensor bias and reconstruct outlet temperature. They have separate inputs, targets and validation meanings. There is no integrated dataset-to-physics diagnostic pipeline.

The intended contribution is reproducible engineering reasoning: preserve favorable and unfavorable benchmark evidence, derive a tractable inverse from declared physical assumptions, compare simple baselines, and expose a failure of identifiability. The system is not presented as a production diagnostic platform, full propulsion simulator, synchronized digital twin or remaining useful life predictor.

## Scope and evidence standard

Existing M2 and MATLAB Level 0/1A/1B results are retained without additional benchmark fitting. Final closure adds only a two-parameter linear least-squares inverse of the existing compressor equation and five prescribed synthetic windows. Numerical recovery is evidence about the stated equations and assumptions. It is not independent validation of marine machinery, fault-detection rates, calibrated reliability or commercial readiness.

The report distinguishes preserved experimental results from newly executed closure verification. All plots have a local evidence path. The final execution and source identity records are in docs/final/verification.json and docs/final/evidence/curation-manifest.json. Detailed historical reports remain available rather than being rewritten to imply stronger claims.

<!-- page -->
# 2. Architecture and reproducibility boundary

The statistical branch uses Python for dataset checks, frozen partitions, training-only preprocessing, model fitting and analysis. Its primary study is complete. Closure reads its existing metrics and copies representative figures; no new official-grid estimator is trained. The physics branch uses MATLAB and the pre-existing conditional perfect-gas compressor reference, with a small batch inverse added for final demonstration.

![Two separate computational investigations](figures/architecture.png)

The branches meet only in scientific interpretation and documentation. UCI targets kMc and kMt are simulator condition multipliers. The synthetic estimator recovers compressor isentropic efficiency eta and an outlet-temperature offset b in kelvin. There is no justified mapping between these quantities in the available release, so their errors are not combined into a single score.

## Reproducible execution

From the repository root in base MATLAB R2024a, run: addpath('matlab/final_demo'); run_demo('outputs/reproduction-01'). The directory must be new. Outputs are results.json with inputs, truth, estimates and metrics; metrics.csv; and estimation.png. No dataset, Python package, network connection or additional MATLAB toolbox is needed for this demonstration. The reference output is preserved in docs/final/evidence/demo.

Original datasets, source history, frozen registry/partitions and ignored experiment directories remain preserved. Curated benchmark summaries and full fold metrics are copied into the release with source hashes. Original prediction/budget files are not all duplicated. Historical benchmark re-execution requires the pinned environment and revisions in docs/m2-reproduction.md; it is unnecessary for the final demonstration.

<!-- page -->
# 3. Dataset benchmark and baseline comparisons

The UCI release contains 11,934 static simulated records: nine lever-speed pairs from 3 to 27 knots, 51 compressor levels and 26 turbine levels, with one row per Cartesian-grid cell. Sixteen published predictors estimate kMc and kMt. No timestamps, field failure endpoints or observed lifetime degradation are supplied [1,2].

The frozen primary study evaluated seven families: training mean, linear least squares, ridge, quadratic polynomial ridge, nearest neighbors, random forest and histogram gradient boosting. Seed 316, candidate grids, feature policy and 21 folds were fixed. There were 588 validation and 147 final-test fits. Transformations used training rows only; configurations were selected by validation and final fits retained the original training partitions [2,3].

Pooled coefficient MAEs (compressor / turbine): random-row polynomial ridge 0.0000884552 / 0.0000972418; condition-pair polynomial ridge 0.0000935771 / 0.0000988831; operating-point training mean 0.0127451 / 0.0065000. Joint success, requiring both absolute errors <=0.001, was 1.0000, 1.0000 and 0.003017 respectively. These are separate protocol winners, not a universal model ranking.

![Preserved unseen-operating-point comparison](figures/benchmark-operating-point.png)

Random rows and condition-pair holdout mainly measure interpolation. Blocked coefficient scenarios probe removed regions and remain separate because they overlap. Operating-point holdout measures transfer across speeds. Polynomial ridge was best on the first two pooled tasks but worst on operating-point pooled objective. Its maximum absolute errors included 0.194898 at 27 knots and 0.162428 at 3 knots. The largest error across all final models was 0.401424 for linear least squares at 3 knots. Predictions were not clipped. These negative findings are retained; the synthetic physics experiment does not demonstrate their resolution.

<!-- page -->
# 4. Governing equations and physical-consistency findings

The compressor model assumes steady mean flow, adiabatic compression, calorically perfect fixed-composition gas, constant cp and gamma, negligible potential-energy change, and no bleed or cooling. Inputs are inlet total temperature T1 in K and absolute total pressures p1,p2 in Pa. Static quantities cannot be substituted without additional information. No component map or mass-flow model is reconstructed [4,5].

Let r=p2/p1 >=1 and a=(gamma-1)/gamma. The implemented relations are:

T2s = T1*r^a; q = T1*(r^a-1)

eta = (T2s-T1)/(T2physical-T1)

T2physical = T1+q/eta; w = cp*(T2physical-T1)

The isentropic relation follows from the perfect-gas entropy balance for a reversible adiabatic reference, with R/cp=(gamma-1)/gamma. Actual adiabatic compression need not be reversible. Compressor efficiency compares ideal and actual enthalpy rises at the same pressure ratio. cp times K gives J/kg; multiplying by an independently known mass rate would be necessary for absolute compressor power.

The existing implementation evaluates the ideal rise using expm1(a*log(r)) to reduce cancellation. At r=1, ideal rise and work vanish and inverse efficiency is undefined. At T1=300 K, r=8, eta=.8, cp=1005 J/(kg K), gamma=1.4, the preserved reference gives T2=604.292748 K and w=305.814212 kJ/kg [5]. These constants are generic illustrative assumptions, not identified marine-engine properties.

Earlier Level 0 calculations exposed dependence on unresolved dataset conventions. Raw-K/absolute-bar assumptions gave apparent compressor efficiencies .728328-.873741, whereas the published-Celsius interpretation with the same pressure assumption gave 1.419101-1.702431 for all 11,934 rows. A common temperature offset preserves observed rise but changes ideal rise through absolute T1. Interpreting published shaft torque as kN m also produced apparent fuel-to-shaft ratios above one across the grid under the stated same-shaft assumptions [4]. These are conditional inconsistencies, not authority to correct the dataset or reconstruct its original plant.

<!-- page -->
# 5. Estimation methodology and identifiability

For each synthetic window, the observed outlet temperature is y_i=T1_i+q_i/eta+b+e_i. Efficiency eta and additive outlet sensor bias b are constant across the window. T1, pressure ratio and gamma are exact known inputs. With alpha=1/eta, the inverse is linear: y_i-T1_i=q_i*alpha+b+e_i. Unweighted least squares minimizes the sum of squared temperature residuals. MATLAB backslash solves the column-scaled design matrix [q/s,1], where s=max(1,max(abs(q))); alpha is recovered by dividing the fitted first coefficient by s.

The physical temperature estimate is T1+q*alpha_hat. The measurement reconstruction adds b_hat. Efficiency loss is eta_reference-eta_hat with eta_reference=.8. A degraded value .76 represents .04 absolute or 5% relative efficiency loss at prescribed pressure ratio. It is not a UCI condition coefficient or a fraction of remaining life. No fault-class threshold is implemented; scenario names describe known synthetic injections.

For the unscaled matrix A=[q,1], det(A' A)=n*sum((q-mean(q))^2). Thus varying q is necessary and sufficient for full column rank. At constant q, infinitely many alpha/b pairs yield the same fitted mean. The code returns undefined eta and b when the scaled SVD rank is less than two, using a numerical cutoff of 1e-10 times the largest singular value. Passing this cutoff does not guarantee practical identifiability: narrow excitation magnifies noise and model error.

![Preserved physical-reference sensitivity and interpretation experiments](figures/compressor-reference.png)

Earlier Level 1A analysis also found rank 16 with 22 coupled unknowns, leaving at least six unidentified directions, although 13 states were locally full rank when parameters were fixed [6]. Static parameter identifiability here must not be described as a demonstrated dynamic observer. No covariance coverage, calibrated uncertainty or independent state validation is established.

<!-- page -->
# 6. Synthetic experiment and quantitative results

Five prescribed cases each use 12 independent steady-state observations, not a time trajectory. The first four repeat pressure ratios 2,4,8 four times at T1=300 K; gamma=1.4 and cp=1005 J/(kg K). Nominal eta is .8; degraded eta is .76; sensor bias is either 0 or 8 K. A fixed sequence bounded by +/-0.2 K perturbs outlet measurements. Its distribution is not a validated sensor-noise model. The fifth case repeats ratio 8 throughout, deliberately eliminating excitation.

Three transparent references are evaluated on the same window: fixed nominal/no bias; efficiency-only least squares with b=0; and bias-only least squares with eta fixed at nominal. The joint estimator has two fitted parameters. These comparisons measure in-window fit and parameter recovery; they are not held-out predictive benchmarks. Fixed-generator truth and inverse share the same physics, so recovery excludes model discrepancy by construction.

Scenario | eta abs. error | bias abs. error K | physical RMSE K | measurement RMSE K
Nominal | 0.00035909 | 0.085047 | 0.094310 | 0.158131
Degradation only | 0.00032407 | 0.085047 | 0.094310 | 0.158131
Sensor bias only | 0.00035909 | 0.085047 | 0.094310 | 0.158131
Combined fault | 0.00032407 | 0.085047 | 0.094310 | 0.158131
Rank failure | undefined | undefined | undefined | undefined

For the combined fault, nominal-model measurement RMSE was 18.591899 K,
efficiency-only RMSE 3.497767 K and bias-only RMSE 4.743175 K, versus
0.158131 K for the joint fit. The scaled design condition number was 4.736863
for each identifiable case; the failure case was numerically rank one.

The metric table reports absolute eta error, absolute bias error, physical-temperature RMSE and measurement-reconstruction RMSE in each identifiable window. Reference RMSEs show when a restricted model absorbs one fault into the other parameter. A better measurement fit alone does not establish that the recovered physical explanation is correct. The rank-failure window is intentionally excluded from parameter-error averaging; undefined estimates are serialized as null, rather than treated as zero error.

The final test record covers an independent hand case with gamma=1.5 and ratios 1/8/27, producing ideal rises 0/300/600 K. With eta=.8 and b=7 K the observations are 307/682/1057 K. Separate tests check rank-failure refusal and invalid dimensions. The final smoke test checks all five cases, bounded identifiable-case errors and successful JSON/CSV/PNG reads. Numerical tolerances verify code behavior, not machinery accuracy.

<!-- page -->
# 7. Reconstruction plots and limitations

![Final synthetic estimation and baseline comparison](evidence/demo/estimation.png)

The curves separate synthetic truth, measured temperature, estimated physical temperature and measurement reconstruction. Observation index labels prescribed steady states; it is not elapsed operating time. The final panel compares in-window measurement RMSE for the four identifiable cases. The rank-deficient case plots truth and measurements but intentionally omits unique estimates. All arrays and per-case baselines are retained in the accompanying JSON and CSV.

The experiment supports a narrow conclusion: with known inlet/pressure/property inputs, sufficiently varying q and a correct two-parameter model, constant efficiency and additive outlet bias can be separated algebraically. It does not show that real compressor degradation follows a fixed-efficiency shift, that a real bias remains constant, or that the same sensor arrangement identifies multiple plant faults.

Pressure and inlet-temperature errors create uncertainty in the regressors. Unknown gamma can confound efficiency. Drifting, multiplicative or correlated biases violate the observation model. Insufficient excitation makes the inverse ill-conditioned. Model mismatch can resemble sensor faults. Constant-property assumptions become questionable across large temperature ranges. Out-of-domain efficiency estimates are flagged without clipping; a small residual is not proof of physical admissibility.

There are no independent machinery observations, component maps, measured mass flows, validated thermodynamic station assignments, field-fault labels, probability calibration or failure-time records. Consequently, there is no supported operational reliability, diagnostic sensitivity/specificity, real-time performance, remaining useful life, commercial readiness or full thermodynamic fidelity claim. No optional experiments or frontend expansion are required to complete this bounded study.

<!-- page -->
# 8. Verification, conclusions and evidence references

## Verification and preservation

The three final estimator tests passed after correcting the initial test-function naming error, which had caused MATLAB to discover zero tests. The final invocation explicitly asserts the expected count. Initial sandbox startup could not read existing MATLAB graphics settings; authorized access allowed execution without installing dependencies or changing system configuration. Actual closure test and smoke outcomes are recorded in docs/final/verification.json. Historical Level 1B records report 30 MATLAB tests and 128 Python tests passed; those suites were not rerun during closure [5].

Frozen M2 protocol, selection registry, partitions, raw experiments and prior source are preserved. Representative figures and full-precision analysis tables have exact-copy provenance hashes. The final source archive is prepared locally and verified against its manifest; it is not a published GitHub release. No push, merge, history rewrite or external tag is performed.

## Conclusions

The UCI benchmark demonstrates strong coefficient-space interpolation and poor unseen-operating-point generalization. The separate MATLAB experiment demonstrates conditional synthetic efficiency/bias recovery, explicit outlet-temperature reconstruction and refusal of a structurally unidentifiable decomposition. The physical-consistency work explains why unknown units, station definitions and parameter coupling prevent stronger interpretation. Together these are a coherent undergraduate computational engineering study with reproducible evidence and stated limits. The project is concluded; earlier speculative development milestones are cancelled.

## Evidence references

[1] Coraddu, A., Oneto, L., Ghio, A., Savio, S., Anguita, D., Figari, M. (2014). Condition Based Maintenance of Naval Propulsion Plants. UCI dataset 316, DOI: 10.24432/C5K31K. Dataset identity and licensing/station ambiguities: docs/dataset-provenance.md. Citation retained from the completed source investigation; no new literature review was performed during closure.

[2] docs/baseline-experimental-results.md; docs/final/evidence/benchmark-summaries.json; benchmark-fold-results.json. Completed M2 findings and full-precision analysis copies.

[3] docs/experimental-protocol.md; docs/statistical-baselines.md; docs/selected-registry.json; docs/m2-reproduction.md. Frozen partitions, family definitions, configuration selection and historical execution identities.

[4] docs/m3-level0-results-v1.md; docs/m3-level0-evidence-v1.json; docs/m3-source-resolution-v1.md. Conditional unit/physical-consistency findings and source limitations.

[5] docs/m3-level1b-results-v1.md; docs/m3-level1b-evidence-v1.json; matlab/m3_level1b/compressor_reference.m. Conditional compressor equation, bounded reference experiments and historical verification.

[6] docs/m3-level1a-evidence-v1.json; matlab/m3_level1a/+m3l1a/assessment.m. Coupled local-rank and sensitivity evidence. Final inverse implementation and executed synthetic results: matlab/final_demo/ and docs/final/evidence/demo/.
