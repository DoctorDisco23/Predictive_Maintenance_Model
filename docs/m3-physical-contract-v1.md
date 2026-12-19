# Level 0 physical measurement and assumption contract v1.0.0

Status: authorized conditional exploratory implementation, not physical validation. The human request following `m3-engineering-design-review.md` authorizes this bounded calculator and local commits, not a Level 1 forward model or estimator. It supersedes the prior implementation hold only within this scope. Original `research_framework`, its 65 assumed YAML values, all frozen M2 definitions/evidence and raw data remain unchanged.

The machine-readable contract is `matlab/m3_level0/measurement-contract-v1.json`: all 18 original columns in immutable order, raw ranges, published units, candidate conversions, station assumptions, evidence and exclusions. The scenario contract is `matlab/m3_level0/scenarios-v1.json`. Both versions are 1.0.0; any material assumption, equation or eligibility change needs a new reviewed version. Source evidence is in `m3-source-resolution-v1.md`. V/S/I/P/U have the meanings defined there. A version number records reproducibility, not source verification.

## Measurement boundary

Raw file: headerless whitespace-delimited 11,934×18; SHA-256 `de0ea69da1efaab8b9655ffed828547d10dd68c1fb8c6e0163e6a988def393a6`. The file and its original scales are never rewritten. Python verifies its bytes and exports exactly seven predictors to MATLAB, preserving one-based file-order IDs; it exports no targets, speed/lever regimes, propeller loads or other channels. IDs are not physical time or estimator features. The calculator rejects extra fields, including kMc/kMt, and never reads benchmark artifacts.

| Column / raw range | Published unit | Candidate SI rule | Station/eligibility and evidence |
| --- | --- | --- | --- |
| lp / 1.138–9.300 | unspecified | None | Supervisory demand unresolved; excluded. V label/U calibration |
| v / 3–27 | knots | ×1852/3600 m/s | Vessel speed convention unresolved; conversion definition exact, unused |
| GTT / 253.547–72784.872 | kN m | raw N m OR ×1000 N m | Conditional same output shaft as GTn; V label/I scale question/P co-location |
| GTn / 1307.675–3560.741 | rpm | ×2π/60 rad/s | Candidate output shaft, not propeller; conditional power pairing |
| GGn / 6589.002–9797.103 | rpm | ×2π/60 rad/s | Candidate gas-generator rotor; unused, no coupling imposed |
| Ts / 5.304–645.249 | kN | No torque conversion allowed | Ambiguous quantity; excluded from all balances |
| Tp / 5.304–645.249 | kN | No torque conversion allowed | Same ambiguity; exact exported equality does not validate symmetry |
| T48 / 442.364–1115.797 | C | raw K OR +273.15 K | HP-exit/PT-inlet candidate; converter capable but calculator excludes this channel |
| T1 / 288–288 | C | raw K OR +273.15 K | Compressor inlet; total-state only by scenario assumption |
| T2 / 540.442–789.094 | C | raw K OR +273.15 K | Compressor outlet; same shared temperature hypothesis as T1 |
| P48 / 1.093–4.560 | bar | ×1e5 Pa; add explicit reference if gauge | HP-exit candidate, unused |
| P1 / .998–.998 | bar | ×1e5 Pa; add explicit reference if gauge | Inlet; total/static and reference conditional |
| P2 / 5.828–23.140 | bar | ×1e5 Pa; add explicit reference if gauge | Outlet; total/static and reference conditional |
| Pexh / 1.019–1.052 | bar | ×1e5 Pa; add explicit reference if gauge | Exact exhaust station unknown; unused |
| TIC / 0–92.556 | % | /100 reported fraction only | Not a fuel law or valve calibration; unused |
| mf / .068–1.832 | kg/s | identity | Candidate combustion fuel input; declared scale, unverified metering/fuel |
| kMc / .950–1.000 | coefficient | identity as dimensionless label | Excluded from calculator, hypothesis choice and development objective |
| kMt / .975–1.000 | coefficient | identity as dimensionless label | Same exclusion; no wear/efficiency/RUL conversion |

No exact-release unit/station has been corrected on the strength of R5's related nomenclature. Published labels are V; their physical correctness is not. Specific numerical plausibility is I. Every executable scenario is P and is marked `P_conditional_not_validated`; the validator rejects promotion to a verified category.

## Fixed scenario definitions, not fitted assumptions

Twelve scenarios cross two temperature choices (`raw_K`, `published_C`), two shaft torque choices (`raw_Nm`, `published_kNm`), and three pressure/state choices:

1. Absolute bar interpreted as total pressure, temperatures treated as total; pressure reference=0 Pa.
2. Gauge bar interpreted as total pressure, temperatures treated as total; pressure reference=101325 Pa, explicitly an illustrative P boundary, not inferred from P1.
3. Absolute bar with unresolved static states; no Mach/velocity conversion. Pressure ratio, ideal outlet temperature, apparent compressor efficiency and specific compressor work are excluded. Converted temperatures, temperature difference and independent shaft/fuel quantities remain reported.

The gauge hypothesis and static exclusion are sensitivity/eligibility cases, not evidence that either applies. All scenarios explicitly declare: calorically perfect adiabatic compressor relation in total enthalpy; `gamma_air=1.4`, `cp_air=1005 J/(kg K)`; GTT/GTn co-located output shaft assumed; `LHV=43,000,000 J/kg`; mf×LHV as the only chemical-energy denominator, without other energy inputs. Values are separately versioned illustrative assumptions, not imported from or calibrated through YAML. The numerical LHV coincides with its placeholder but has no new fuel-source authority. No sensor covariance, parameter probability distribution or calibrated uncertainty is supplied.

The callable API also supports `shaft_pair=unresolved_excluded`, which disables power and apparent fuel-to-shaft efficiency while retaining conversions; verified in deterministic tests. Custom scenarios must supply every field and valid positive property values; no silent defaults in the calculator. Changing these is transparent conditional analysis, not estimator calibration permission.

## Implemented analytical relationships

Under the applicable scenario, let all T be K and p be absolute total Pa, Q be N m, N be rpm, cp J/(kg K), LHV J/kg and mf kg/s:

`pi_c=p2/p1`; `deltaT=T2−T1`; `T2s=T1*pi_c^((gamma−1)/gamma)`;

`eta_c_app=(T2s−T1)/deltaT`; `w_c=cp*deltaT` J/kg;

`omega=N*2*pi/60` rad/s; `Pshaft=Q*omega` W;

`Pfuel=mf*LHV` W; `eta_fuel_shaft_app=Pshaft/Pfuel`.

The ideal rise uses `expm1(a*log(pi_c))` to reduce cancellation near pi=1. Compressor specific work is total-enthalpy rise under the constant-property assumption; it excludes unmeasured bearing/accessory work and is not total compressor power (airflow missing). No map, turbine efficiency, combustion closure, gearbox, propeller, hull, dynamics, health inversion or residual diagnosis exists. These are generic analytical definitions, not claimed original simulator equations. Generic thermodynamic support: [NASA compressor thermodynamics](https://www.nasa.gov/aeronautics/aeronautics-stem/bga/compressor-thermodynamics/), [MIT §11.6.5](https://web.mit.edu/16.unified/www/SPRING/propulsion/notes/node85.html); the engineering review gives derivations and applicability limits.

Dimensions: pressure ratio/efficiencies are dimensionless; cp×K=J/kg; N m×s⁻¹=W; kg/s×J/kg=W. Radian is dimensionless in this check. Positive total temperatures/pressures, compression pi>=1 and nonnegative torque/speed/fuel are the admitted domain. No expansion/astern model is implied. Efficiency requires deltaT>0; zero pressure/temperature rise gives undefined 0/0 efficiency rather than a fabricated unit value. Zero shaft speed/torque gives zero power, zero fuel gives zero energy and undefined efficiency. Ratios above one are retained and flagged, never clipped or automatically used to choose a hypothesis.

Malformed schema/scenario/type/shape errors raise errors; per-row nonfinite/domain failures become NaN with quantity-specific reasons. JSON encodes them as `null` with finite/invalid/reason counts. Conversion itself can describe a negative coordinate, but such a coordinate is not eligible for equations requiring positivity. Converted-channel nonfinite reasons and dependent-input invalid reasons remain distinct. Summary statistics use finite outputs only and always report denominator counts; excluded quantities have null min/max/mean and all rows invalid. This is explicit conditional reporting, not silently dropping failed benchmark predictions.

## Deterministic verification and reproducibility

MATLAB is authoritative. The Python script only prepares hash-bound JSON and checks its return schema/counts/units and a fixed analytical fixture. It does not implement a competing full-grid physics calculator. MATLAB tests cover hand arithmetic, SI round trips, dimensional scaling, limiting cases, alternative hypotheses, invalid domains, nonfinite/overflow handling, excluded stations/shafts, extra/target field rejection, vectorization, null encoding and overwrite refusal. Mathematical verification cannot establish source conventions or physical validation.

Hand case: T1=300 K, p1=1 bar, p2=128 bar, gamma=7/5, T2=1425 K. Since `128^(2/7)=4`, T2s=1200 K, deltaT=1125 K, eta=.8 and w=1005×1125=1,130,625 J/kg. For Q=1000 N m, N=60 rpm, omega=2π rad/s, power=2000π W. For mf=.1 kg/s and LHV=43 MJ/kg, fuel energy=4,300,000 W and ratio=2000π/4,300,000. This synthetic identity is independent of all grid labels and no plant is claimed to operate at this point.

A second independent hand case exercises the published-unit branches: T1=26.85 C, T2=426.85 C, p2/p1=8, gamma=3/2 and cp=1000 J/(kg K). Absolute temperatures are 300/700 K; `8^(1/3)=2`, so ideal T2s=600 K, apparent eta=.75 and specific work=400,000 J/kg. Q=2 kN m at 3000 rpm gives 200,000π W; mf=.2 kg/s and explicitly different LHV=40 MJ/kg give 8,000,000 W and apparent ratio π/40. These deliberately synthetic property choices verify arithmetic, not real fuel/gas behavior.

From the repository root, use a new input/output directory; never overwrite evidence:

```powershell
$py = '.\.venv\validation\Scripts\python.exe'
$run = Join-Path 'artifacts' ('m3-level0-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $run | Out-Null
& $py -B scripts/m3_level0_interchange.py prepare navalplantmaintenance.csv "$run/input.json"
& 'C:\Program Files\MATLAB\R2024a\bin\matlab.exe' -batch "addpath('matlab/m3_level0'); r=runtests('matlab/m3_level0/tests'); assertSuccess(r); run_level0('$run/input.json','matlab/m3_level0/scenarios-v1.json','$run/calculation');"
& $py -B scripts/m3_level0_interchange.py verify "$run/calculation" matlab/m3_level0/scenarios-v1.json
& $py -B -m pytest -p no:cacheprovider -ra tests research_framework/tests/m3
```

The run emits `summary.json` and the synthetic `interchange-result.json`. Input preserves raw numerical values of selected channels. Summary contains every scenario verbatim, units, min/max/mean, invalid/reason counts and above-one flags; no target coefficients or predictive metrics. MATLAB availability/startup failures must be reported, never replaced with a Python authoritative implementation. Output directory/file reuse is rejected; these simple guards are for serial local runs, not a concurrent publication service.

## Governance and stop boundary

Whole-grid descriptions include previously exposed M2 test cases and are exploratory. They must not be treated as training-only feature selection or untouched confirmation. The documentation-only feature proposal is in `m3-physics-feature-spec-v1.md`. Further human decisions are required before estimator fitting or Level 1: source/unit/station adjudication or explicit conditional claim acceptance, identifiable model boundary/parameters, independent reference cases, prospective training-only protocol and independent confirmation governance. No residual, failure probability, degradation/efficiency equivalence, RUL or field/twin claim follows from this calculator.
