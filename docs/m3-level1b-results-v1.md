# M3 Level 1B: conditional compressor reference and residual model

21 December 2026. Starting revision `7cb900c485f27d6785397702970b413e8c41b0a2`, branch `development/m2-data-foundation`. **Conditional synthetic capability accepted; physical validation blocked.** The new human instruction authorises Level 1B within the [Level 1A gate](m3-level1a-spec-v1.md). That gate explicitly permits synthetic verification when independent physical references are unavailable. No physical reference, uncertainty model or physical error tolerance has been manufactured. No dataset row was used by the new model or demonstration, no parameter was fitted, and no M2 experiment was repeated.

## Capability and mathematical contract

`matlab/m3_level1b/compressor_reference.m` reuses the unchanged `m3l1a.component` compressor branch. Six explicit scalar inputs are inlet total temperature T1 [K], absolute total inlet/outlet pressures p1,p2 [Pa], independently specified reference isentropic efficiency eta_ref [1], cp [J/(kg K)] and gamma [1]. All must be finite real numeric scalars; T1,p1,p2,cp>0, p2>=p1, 0<eta_ref<=1, gamma>1. Stations 1 and 2 are compressor inlet and delivery. Steady mean, adiabatic, calorically perfect, fixed-composition air, negligible potential-energy change and no bleed/cooling are assumptions. R=cp*(1-1/gamma)>0 is implied; no composition is recovered. Total quantities include kinetic energy; static values require additional unavailable velocity information. Gauge pressure requires an explicitly justified conversion before calling the model. No unit or station inference occurs.

With a=(gamma-1)/gamma, the executable relationships are

```
pi_c = p2/p1
T2s = T1*pi_c^a
T2pred = T1 + T1*(pi_c^a-1)/eta_ref
wpred = cp*(T2pred-T1)
eta_app = (T2s-T1)/(T2obs-T1)
wobs = cp*(T2obs-T1)
rT = T2obs-T2pred
```

The ideal rise uses `expm1(a*log(pi_c))` to limit cancellation. cp*K has units J/kg; no mass rate or absolute compressor power is inferred. Equation derivation and generic NASA/MIT provenance are inherited from Level 1A; no new source investigation or original-plant parameter claims are made.

Optional T2obs is a finite positive total temperature in K. Prediction fields are separate from `observed_*` and `apparent_eta`. If no observation is supplied, observation/residual fields are NaN (JSON null). Observed work may be negative or apparent efficiency may exceed one; those values are retained with explicit observation flags rather than clipped. Nonfinite work or malformed observations are rejected. Nonpositive observed rise makes inverse efficiency undefined. A positive rise must exceed `sqrt(eps)*max(1,T1,T2obs)` K to resolve the inverse; this floating-point guard is not a noise threshold. At pi_c=1, predicted rise/work are zero and inverse efficiency is undefined. No signed/astern/expansion model is supplied.

With an observation, `eta_origin` must be explicitly declared `independent_reference` to emit rT. The default `unverified` and `same_observation` both suppress rT as NaN with a reason. The caller is responsible for truthful provenance: software cannot prove experimental independence or catch a caller falsely declaring a fitted efficiency independent. The demo uses an independently chosen eta=.8, then independently specified perturbations. No observed efficiency is fed back into the reference prediction. Residuals remain descriptive if the observation is flagged inadmissible; an independent declaration does not make them validated fault indicators.

## Synthetic experiment and engineering findings

All ranges are invented bounded demonstrations, not marine-plant specifications or stochastic uncertainty distributions. The nominal case uses T1=300 K, p1=100000 Pa, eta=.8, cp=1005 J/(kg K), gamma=1.4. cp/gamma are the same generic air illustrations carried from Level 0/1A; they are not sourced properties of the released simulator. At high predicted temperatures, constant cp/gamma are a mathematical simplification with no validated accuracy claim.

| Experiment | Fixed conditions and changed quantities | Finding |
| --- | --- | --- |
| Pressure / inlet temperature | 60 ratios from 1 to 12; T1=280,300,320 K; eta,cp,gamma fixed | Predicted outlet temperature and specific work increase with ratio and inlet temperature |
| Reference efficiency | 60 eta values .65-.95; ratio=8, T1=300 K | Higher eta lowers required rise/work; this is a fixed-pressure-ratio comparison, not a component-map operating law |
| Observation perturbation | -20:2:20 K added to fixed nominal predicted outlet | Residual changes one K per K observation change; prediction remains fixed |
| Interpretation alternatives | Invented raw T1=300, T2=650; ratio=8; add either 0 or 273.15 K to both | Observed work remains 351.750 kJ/kg, but absolute-temperature-based predictions and efficiencies differ materially |
| Bounded property/reference variation | T1=295-305 K, eta=.75-.85, cp=980-1030, gamma=1.38-1.42; ratio=8 | Evaluate all 16 corners, yielding envelopes below; no confidence coverage is implied |

At nominal ratio 8, T2s=**543.434199 K**, T2pred=**604.292748 K**, wpred=**305.814212 kJ/kg**. The bounded corners span T2pred=**563.231441-650.561686 K**, wpred=**262.866812-355.928537 kJ/kg**. For this rectangular parameter domain, T2 rise increases with T1 and gamma and decreases with eta; work also increases with cp. Thus corner extrema bound this specific perfect-gas calculation throughout the stated box. These envelopes mix physical-property and assumed-reference variation and do not establish model discrepancy or measurement uncertainty.

The raw-K interpretation gives eta_app=**.695526282**, rT=**45.707252 K**; the shared Celsius-offset interpretation gives eta_app=**1.328802961**, rT=**-231.351295 K**. The latter is flagged above one. A common offset preserves temperature differences but changes the ideal rise through absolute T1. This synthetic inconsistency does not prove dataset unit corrections. The released dataset hypotheses and Level 0 findings remain unchanged.

Plots are combined in one readable six-panel MATLAB figure: `artifacts/m3-level1b-v1/demo/compressor-experiments.png`. Numerical arrays, reference results, interpretations and all corners are in `artifacts/m3-level1b-v1/demo/summary.json`. The PNG was visually inspected for labels and readability. [Tracked evidence](m3-level1b-evidence-v1.json) retains numerical findings and output/source hashes; local ignored artifacts remain preserved.

## Verification and acceptance

One elevated MATLAB batch used the previously successful startup access method without changing MATLAB configuration. R2024a Update 9: **30 passed, 0 failed, 0 incomplete**: 7 Level 1B, 11 Level 1A and 12 Level 0. One Python regression invocation: **128 passed**, one existing runpy warning, 26.68 s. Existing Python estimator tests use synthetic fixtures; no protected-grid fitting was repeated.

New tests cover the independent hand case pi=128, gamma=1.4 giving T2s=1200 K, T2pred=1425 K, w=1130625 J/kg; supplied T2obs=1430 K gives residual=5 K. They also cover agreement with frozen Level 0/1A equations, dimensional/scaling relationships, monotonicity, no-compression and inverse-efficiency limits, invalid inputs, reference independence, unchanged predictions under observation perturbations and both temperature interpretations. Temperatures/residual hand comparisons use 1e-10 K absolute tolerance, work comparisons 1e-7 J/kg, dimensionless/perturbation identities 1e-12; exact copied quantities use exact equality. These tolerances verify floating-point arithmetic, not physical predictive accuracy. Existing suites and their tolerances are unchanged.

The established baseline-manifest byte audit verified **865 pre-existing files**, including **771 M2 inventory entries**, all existing MATLAB implementations and Level 0/1A run evidence. The original README edit and untracked engineering review were preserved. Preservation branch remains unchanged. No audit infrastructure was added. See companion evidence for hashes and final integrity results.

Level 1B acceptance: executable parameter-editable conditional reference, independent-declaration residuals, reproducible synthetic numbers and plots, relevant regressions and evidence preservation are satisfied. Independent physical validation remains blocked by unavailable unit/station authority, applicable efficiency/property references and independent cases with uncertainty and prespecified physical residual tolerances. There is no airflow, power, map, degradation, fault-detection or field-validation claim.

Decision L1B-D1: accept the conditional synthetic capability under the gate's synthetic-only exception. Decision L1B-D2: prohibit physical-validation interpretation until independent evidence is supplied. The next defensible engineering milestone is independently sourced compressor-reference validation with reviewed station/units, applicable properties, efficiency and uncertainty-informed acceptance tolerances; it requires separate authorisation. No Level 1C work has begun.

## Hands-on use and reproduction

From the repository root in MATLAB:

```matlab
addpath('matlab/m3_level1b','matlab/m3_level1a');
o = compressor_reference(300,1e5,8e5,.8,1005,1.4,650,'independent_reference')
demo_compressor('artifacts/my-compressor-demo-01');
```

The demonstration is an ordinary function with clearly editable parameters at its top. It refuses an existing output directory, keeps its plot invisible for batch use, saves the PNG and prints the numerical summary. View the plot with:

```matlab
image(imread('artifacts/my-compressor-demo-01/compressor-experiments.png')); axis image off
```

Alternatively open the PNG using the operating system; the model/demo does not require Image Processing Toolbox.

Exercise: change `eta_ref=.8` to `.9`, use a new output directory, and compare T2/work at ratio 8. They should decrease while the prescribed pressure ratio is unchanged. Then call the model twice with observations 650 and 655 K at the same reference: predictions stay fixed and residual increases by exactly 5 K. Finally set `eta_origin='same_observation'` and confirm residual suppression. Do not treat any of these controlled perturbations as a validated fault signature. The separate efficiency sweep has its own editable range; changing eta_ref affects the nominal and ratio/inlet sweeps.

Relevant verification commands (new output directory required; already executed once for this milestone):

```powershell
& 'C:\Program Files\MATLAB\R2024a\bin\matlab.exe' -batch "addpath('matlab/m3_level1b','matlab/m3_level1a'); r=runtests({'matlab/m3_level1b/tests','matlab/m3_level1a/tests','matlab/m3_level0/tests'}); assertSuccess(r); demo_compressor('artifacts/my-compressor-demo-02');"
& .\.venv\validation\Scripts\python.exe -B -m pytest -p no:cacheprovider -ra tests research_framework/tests/m3
```
