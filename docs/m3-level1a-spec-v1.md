# M3 Level 1A: restricted steady-state mathematical specification v1

Date: 21 December 2026. Status: **bounded formulation and synthetic mathematical verification complete; coupled plant identification blocked**. Starting revision `a32e55b6dafa91279ebbcfdcd7f5ede9d66ff91b`, branch `development/m2-data-foundation`. The explicit Level 1A human request supersedes earlier implementation holds only for this specification and isolated synthetic verification. It does not authorise Level 1B, calibration, final-test fitting, dynamics or a digital-twin claim. Recovery reused completed test outputs without rerunning MATLAB or Python.

Repository reconciliation: the M2.8 and Level 0 closure records supersede historical pending-work paragraphs. The engineering review is an existing untracked user file; README is already modified. Neither is part of this commit. No separate decision register exists in the inspected roadmap: the decision register below supplements `project.md`'s technical decisions. Existing framework parameters remain provisional and unused. Preservation branch remains `0e64a6400585ae295cd850924fdbdece8a7d72f3`. External original workspace/backup integrity cannot be certified by this repository-local audit.

## Evidence and assumptions

The released columns are simulator observations, not direct physical sensor measurements. A published name/unit is evidence of the release dictionary, not proof of physical calibration. Source and uncertainty classes are carried from [Level 0 contract](m3-physical-contract-v1.md), [source register](m3-source-resolution-v1.md), [results](m3-level0-results-v1.md), [readiness](m3-readiness.md), [M2 closure](m2-reproduction.md), and the existing engineering review. No further source search was performed during recovery.

Generic equation provenance inspected in the preceding execution: [NASA compressor thermodynamics](https://www.grc.nasa.gov/www/k-12/airplane/compth.html) supports total-state pressure/temperature/work relations; [NASA turbine thermodynamics](https://www.nasa.gov/aeronautics/aeronautics-stem/bga/power-turbine-thermo/) supports expansion work and efficiency; [MIT propulsion notes, 11.6](https://web.mit.edu/16.unified/www/SPRING/propulsion/notes/node85.html) supports station conventions, departures from ideal behaviour and burner conservation; [ITTC Open Water Test, 2021 revision 04, section 2.1, p.3](https://ittc.info/media/11808/75-02-03-021.pdf) defines nondimensional propeller quantities at model scale. These are generic references, not original-plant specifications or proof of full-scale applicability. Equations below are derived from conservation and explicit ideal-gas assumptions. NASA's simplified presentation must not be read as saying that adiabatic compression is necessarily isentropic: reversibility is additionally required.

| ID | Conditional assumption / unresolved dependency | Consequence |
| --- | --- | --- |
| A1 | Steady, one-dimensional mean control volumes; no accumulation, potential-energy change, external heat transfer in compressor/turbines | No transients, inertia identification or degradation rates |
| A2 | All model T are positive absolute total K; all p positive absolute total Pa | Raw temperature offset and pressure reference must be explicitly selected; static observations require unavailable Mach/velocity information |
| A3 | Calorically perfect air and combustion gas, separate constant cp and gamma; fixed composition within each stream | No temperature-dependent property or composition inference; cp and gamma imply R=cp(1-1/gamma)>0 |
| A4 | No bleed, cooling injection, leakage or extraction; fuel mass retained | mg=ma+mf; adding real cooling requires new equations and evidence |
| A5 | Effective combustion efficiency represents chemical heat release; fuel sensible enthalpy separately defined | Unknown LHV, fuel, enthalpy reference and loss bookkeeping prevent burner identification |
| A6 | Candidate HP turbine drives compressor; candidate LP turbine drives output; separate mechanical efficiencies and accessory losses | An illustrative two-spool topology, not a verified release architecture; no gearbox or electric path inferred |
| A7 | GTT/GTn co-located; T48/P48 are HP outlet; Pexh equals LP outlet total pressure | Optimistic observation model only; duct losses and shaft assignment unresolved |
| A8 | No component maps, flow laws, controller laws, propeller geometry, pitch or shaft speed definitions available | Full forward closure unavailable; do not fill missing relations with YAML values |
| A9 | Error covariance, noise model, model discrepancy and parameter uncertainty unavailable | No weighted likelihood, confidence intervals or calibrated failure probabilities |

## Station and complete release mapping

Local stations deliberately differ from NASA numbering: 1 compressor inlet, 2 compressor delivery/burner inlet, 3 burner exit/HP inlet, 4 HP exit/LP inlet, 5 LP exit before any exhaust duct. The release name “48” is mapped to local 4 only under A7. Station 5 is not automatically ambient. Station 3 and T5 are unobserved. Total enthalpy includes kinetic energy; static-to-total conversion requires velocity or Mach, not bar-to-Pa conversion alone.

Notation: raw r; common temperature offset bT is 0 or 273.15 K; candidate p=1e5*r+bp, bp=0 or an explicitly supplied gauge reference; torque Q=sQ*r with sQ=1 or 1000 N m per raw unit. None is an adjudicated correction. For static ideal gas, Tt=T[1+(gamma-1)M²/2], pt=p[1+(gamma-1)M²/2]^(gamma/(gamma-1)); unavailable M prohibits applying these conversions.

| Order / column | Released unit | Role and conditional mapping | Equation/dependency |
| --- | --- | --- | --- |
| 1 lp | unspecified | Observed supervisory context only; schedule latent | No physical equation; not independent fuel excitation |
| 2 v | knots | Observed context V=r*1852/3600 m/s; water/ground reference unknown | E11 only if advance/wake law independently supplied |
| 3 GTT | kN m | Observed output torque candidate, scale unresolved | E7, h5=Po/omega_o |
| 4 GTn | rpm | Conditioned output speed omega_o=r*2*pi/60 | E7, h5; no propeller RPM inference |
| 5 GGn | rpm | Conditioned candidate HP speed omega_g=r*2*pi/60 | E7; absent maps means no gas-path closure |
| 6 Ts | kN, named torque | Observed raw starboard load; dimension unresolved | E11 excluded; cannot convert force to torque |
| 7 Tp | kN, named torque | Observed raw port load; dimension unresolved | E11 excluded; equality Ts=Tp is export redundancy |
| 8 T48 | Celsius | Observed candidate T4=r+bT | H1/H2/L1/L2; not HP inlet |
| 9 T1 | Celsius | Conditioned T1=r+bT | C1/C2; constant raw 288 |
| 10 T2 | Celsius | Observed candidate T2=r+bT | C1/C2/B3 |
| 11 P48 | bar | Observed candidate p4=1e5*r+bp | H1/L1 |
| 12 P1 | bar | Conditioned p1=1e5*r+bp | C1; constant raw .998 |
| 13 P2 | bar | Conditioned p2=1e5*r+bp | C1/B2; not a map-predicted output |
| 14 Pexh | bar | Observed candidate p5=1e5*r+bp | L1 only under A7 |
| 15 TIC | percent | Observed context qTIC=r/100 | No calibrated fuel law; zero signal need not mean zero fuel |
| 16 mf | kg/s | Conditioned positive fuel mass rate | B1/B3/E8 |
| 17 kMc | dimensionless | Released simulator target coordinate, not a sensor or efficiency | No supported physical equation |
| 18 kMt | dimensionless | Released simulator target coordinate, affected stages unknown | No supported physical equation |

The following dependency graph includes all columns. Context and target nodes deliberately have no closure edge.

```mermaid
flowchart LR
  A["T1 P1 P2 + eta_c gamma_a"] --> C[C1: T2]
  C --> CW["C2: Pc, needs ma cp_a"]
  B["mf + burner properties"] --> BC["B1 B2 B3: mg p3 T3"]
  C --> BC
  D["T48 P48: candidate T4 p4"] --> H[H1 H2]
  BC --> H
  D --> L[L1 L2]
  E["Pexh: conditional p5"] --> L
  H --> S[S1 S2: shaft balances]
  CW --> S
  L --> S
  Q["GTT GTn: conditional Q omega_o"] --> P[E7 E8 E9: shaft/fuel]
  F[mf] --> P
  G["GGn: omega_g"] --> R["Torque conversion only; maps missing"]
  CT["lp v TIC: context"] --> U["Schedule and advance relations unavailable"]
  PP["Ts Tp: ambiguous loads"] --> X["E11 excluded"]
  K["kMc kMt: target coordinates"] --> Z["Map transformations unavailable"]
```

## Governing equations and registry

Derivation: ds=cp*dT/T-R*dp/p=0 for reversible constant-composition ideal gas gives Tout_s/Tin=(pout/pin)^a, a=(gamma-1)/gamma. For an adiabatic component the steady-flow first law gives compressor work input h2-h1 and turbine work output hin-hout. Actual irreversible work differs from the isentropic reference. Use a_a for air and a_g for combustion gas.

| ID | Definition / equation | Units and conditions |
| --- | --- | --- |
| E1 | pi_c=p2/p1; T2s=T1*pi_c^a_a | Dimensionless, K; A1-A3; pi_c>=1 |
| E2 | eta_c=(T2s-T1)/(T2-T1); T2=T1[1+(pi_c^a_a-1)/eta_c] | Dimensionless, K; nonzero rise for inverse eta; 0<eta_c<=1 |
| E3 | wc=cp_a(T2-T1); Pc=ma*wc | J/kg, W; air mass basis, not net output power |
| E4 | mg=ma+mf; mg*h3=ma*h2+mf*(hf+eta_b*L) | kg/s, W; A4-A5, no separately double-counted burner heat loss |
| E5 | Tout_s=Tin*(pout/pin)^a_g; eta_t=(Tin-Tout)/(Tin-Tout_s) | K, dimensionless; A1-A3, 0<pout<=pin, 0<eta_t<=1 |
| E6 | wt=cp_g(Tin-Tout); Pt=mg*wt | J/kg gas, W; applies independently to HP 3->4 and LP 4->5 |
| E7 | omega=2*pi*N/60; Q=P/omega; P=Q*omega | rad/s, N m, W; same shaft, rad dimensionless; inverse requires omega>0 |
| E8 | Pfuel=mf*L | W; L>0 J/kg, mf>0; excludes fuel sensible and other inputs |
| E9 | eta_th,net=Po/Pfuel | Dimensionless; only thermal efficiency if Po is net useful fuel-only output within a justified boundary; otherwise apparent ratio |
| E10 | 0=sum(driving powers)-sum(load powers)-losses on each shaft | W; zero angular acceleration; efficiencies applied once; topology must be known |
| E11 | J=VA/(nD); Qp=rho*n²*D^5*KQ(J,pitch,...); thrust=rho*n²*D^4*KT(J,pitch,...); Pp=2*pi*n*Qp | J,KQ,KT dimensionless; n rev/s, D m, rho kg/m³, VA m/s, Qp N m, thrust N; forward rotation n,D,rho>0; no coefficients supplied |

For E4, h2=cp_a(T2-Tr), h3=cp_g(T3-Tr), and hf is fuel sensible enthalpy on the same declared reference Tr; L is compatible lower heating value. The effective caloric model fixes chemical reference bookkeeping in eta_b*L. Changing Tr or composition without consistent enthalpy/fuel definitions changes the model and cannot be treated as mere coordinate conversion. A detailed reacting-mixture model would require species enthalpies and chemistry; none is implemented. Numerical cp_g=1150 and gamma_g=1.33 are invented demonstration properties, not composition measurements.

For E11, VA could equal (1-wake)*V only with a justified water-relative speed and wake definition; no such value is adopted. Q proportional to n² and P proportional to n³ hold only for fixed KQ and geometry, not generally fixed vessel speed or changing pitch. A hypothetical reduction gear r=omega_in/omega_out would give Pout=eta_gear*Pin and Qout=eta_gear*r*Qin for a single power path. No r, eta_gear, common propeller speed, hull resistance or port/starboard power split is inferred here. No dynamic balance or inertia parameter is introduced.

## Explicit residual and observation system

Vectors below define the exact order in `residuals.m`. This is a candidate consistency system, not a closed production forward solver.

`x=(T2,T3,p3,T4,p4,T5,p5,ma,mg,Pc,PH,PL,Po)` has 13 states. Temperatures K, pressures Pa, mass rates kg/s, powers W. All temperatures, pressures and mass rates >0; powers >=0; p2>=p3>=p4>=p5>0 and p2>=p1. These are latent physical states except candidate observed T2,T4,p4,p5 and derived Po. Negative/astern operation is outside scope.

`u=(T1,p1,p2,mf,omega_g,omega_o)` has 6 strictly positive conditioned inputs in K,Pa,Pa,kg/s,rad/s,rad/s. “Input” means conditioned for this assessment, not independent experimental excitation: fuel, pressure and speeds may all be controller responses. omega_g does not enter F because no component-speed map exists.

`theta=(cp_a,gamma_a,cp_g,gamma_g,L,hf,Tr,eta_c,eta_b,delta_b,eta_H,eta_L,eta_mH,eta_mL,lossH,lossL)` has 16 parameters. cp>0 J/(kg K), gamma>1 dimensionless, L>0 J/kg, hf any finite J/kg, Tr>0 K; efficiencies in (0,1], burner pressure-loss fraction delta_b in [0,1), losses >=0 W. No parameters are sourced for the original plant. In the rank demonstration the first seven are fixed assumptions and the last nine are unknowns. Constant efficiencies across release rows are not established.

Define `F(x,u,theta)=0` using these 11 residuals, with each listed dependency explicit:

| Residual | Expression | Dimension |
| --- | --- | --- |
| C1 | T2-T1*[1+((p2/p1)^a_a-1)/eta_c] | K |
| C2 | Pc-ma*cp_a*(T2-T1) | W |
| B1 | mg-ma-mf | kg/s |
| B2 | p3-(1-delta_b)*p2 | Pa |
| B3 | mg*cp_g*(T3-Tr)-ma*cp_a*(T2-Tr)-mf*(hf+eta_b*L) | W |
| H1 | T4-T3*[1-eta_H*(1-(p4/p3)^a_g)] | K |
| H2 | PH-mg*cp_g*(T3-T4) | W |
| L1 | T5-T4*[1-eta_L*(1-(p5/p4)^a_g)] | K |
| L2 | PL-mg*cp_g*(T4-T5) | W |
| S1 | eta_mH*PH-Pc-lossH | W |
| S2 | Po-eta_mL*PL+lossL | W |

The conditional SI observation model is `y=h(x,u,theta)+epsilon`, `h=(T2,T4,p4,p5,Po/omega_o)`, five outputs with units `(K,K,Pa,Pa,N m)`. epsilon has matching component units and unknown distribution/covariance; systematic station/unit/model errors cannot be cured by labelling them random noise. For observed-minus-predicted residuals use y-h, separately from the zero-balance residuals F. Reusing T2 to compute eta_c and then predicting T2 is an algebraic identity, not independent validation.

For completeness, the full release observation vector in file order can be represented as
`H=(q_lp,q_V*3600/1852,Po/(omega_o*sQ),omega_o*60/(2*pi),omega_g*60/(2*pi),q_Ts,q_Tp,T4-bT,T1-bT,T2-bT,(p4-bp)/1e5,(p1-bp)/1e5,(p2-bp)/1e5,(p5-bp)/1e5,100*q_TIC,mf,q_kMc,q_kMt)`.
Here q are externally observed context/label coordinates; q_Ts/q_Tp retain raw ambiguous units, and labels are bookkeeping, not thermodynamic predictions. Conditioning identities and context copies add no independent physical constraints. The five-output model is the optimistic thermodynamic subset; unresolved A7 can remove outputs. bT,bp,sQ are discrete conditional interpretation choices, not fitted parameters. No complete physical observation model for all 18 columns can be inferred.

## Identifiability and state recoverability

With all parameters known, F supplies 11 scalar equations for 13 states, leaving at least two degrees of freedom before observations. With nine unknown physical parameters and five conditional observations, the augmented system has at most 16 constraints for 22 unknowns. At a regular solution of rank 16 the level set is locally six-dimensional. Equation counting alone cannot establish rank, independence, global uniqueness, admissible solutions or parameter identifiability: constraints may be dependent, symmetries may survive, and isolated singular solutions require separate reasoning. Additional release rows do not justify treating all component parameters as fixed constants without maps or operating laws.

The scaled synthetic Jacobian of `(F,h)` with respect to `(x,theta[8:16])` has rank **16**, stable across central-difference steps 1e-4,1e-5,1e-6. This verifies six local undetermined directions at that interior example, not just a count. At step 1e-5 its 16 returned singular values are:
`20.438654,12.387393,4.609316,3.391204,2.494105,1.693071,1.508745,1.444866,1.277013,1.008317,.933063,.529043,.422922,.305260,.272870,.165994`.
The remaining six right-null directions of the 16x22 matrix are implicit; an economy SVD does not report six extra zeros. The state-only 16x13 Jacobian has rank **13**, singular-value range `.1011477173..20.43863097`, when all parameters are fixed and all five observations are admitted. This is local algebraic state recoverability, not dynamic observability or parameter identification, nor proof of global uniqueness. Unknown parameters destroy joint uniqueness even when the state block has full column rank.

Symbolic examples strengthen the interpretation:

- With known gamma and compatible station quantities, eta_c,app=T1*(pi_c^a-1)/(T2-T1) is uniquely computable for nonzero rise. Unknown gamma gives a continuum eta_c(gamma); a single point cannot identify both. cp never occurs in this temperature response, so its sensitivity column is exactly zero. wc needs externally supplied cp; Pc additionally needs unavailable airflow.
- Even an optimistic isolated power relation P=ma*w*eta_m with known w has symmetry ma->c*ma, eta_m->eta_m/c within admissible bounds. Only the product is identified. The synthetic product Jacobian has singular values `5.3396629107,4.9766256e-16`; invariance error is `2.3283064e-10 W`. Separate mechanical losses introduce further ambiguity.
- Burner observations cannot separate eta_b and L when only their product enters; absent T3 and ma further confound energy release. Turbine pressure ratios alone cannot determine efficiencies or work without both temperatures and mass flow. Neither eta_H nor eta_L is identified from T48/P48/Pexh alone.

Practical sensitivity demonstration: assume a single constant eta=.8 and gamma=1.4, with dimensionless output T2/T1 and derivatives with respect to relative parameter coordinates. Analytical columns are `-(pi^a-1)/eta` and `pi^a*log(pi)/(eta*gamma)`. For synthetic pressure ratios [2,4,8], singular values are `[4.090572620,.05874179819]`, condition number 69.6365; for [1.001,1.002,1.003], `[.003595952332,1.100485633e-7]`, condition number 32676.0. Both have rank two at the chosen threshold; near-unity compression makes the columns nearly proportional. cp would add an unobservable third parameter. Numerical versus analytical errors are 9.20e-11 and 4.96e-12. These illustrate sensitivity to excitation, not practical identifiability of this release: no measured noise floor, confidence bounds or justified constant-efficiency law exists. A +5% cp change gives +5% work; a +5% L change gives efficiency divided by 1.05. These are sensitivities, not uncertainty intervals.

No justified one-to-one mapping exists from kMc/kMt to eta_c/eta_t, pressure ratio, mass flow or map displacement. Related-source evidence of flow/efficiency reduction mechanisms does not specify the exact-release coupling, normalisation, corrected-speed coordinates, map surfaces or affected turbine stages. A generic corrected flow depends on mass rate, inlet total temperature and pressure relative to declared references; those relations cannot supply an unavailable baseline map. Regression to labels would not identify the missing physical transformation. No coefficient-to-efficiency mapping is implemented or recommended.

## Carry-forward findings and recommended boundary

No full-grid calculation was repeated. Level 0 records apparent compressor eta .728328-.873741 for raw-K/absolute-total versus 1.419101-1.702431 for published-C/absolute-total. Gauge-total with illustrative 101325 Pa reference changes these to .465290-.616006 and .906589-1.200249. Published kN m with assumed shaft pairing and L=43 MJ/kg gives apparent shaft/fuel ratios 10.171915-370.315896, versus .010172-.370316 for raw N m. These contradict conjunctions of assumptions, not prove corrected units. T48 is not independently adjudicated by the compressor result.

The largest defensible dataset-evaluable boundary remains the **conditional compressor station pair**, with pressure ratio, temperature rise, apparent isentropic efficiency under specified gamma, and specific work under specified cp. Shaft/fuel conversion remains a separate conditional indicator, not thermodynamic closure. Airflow, compressor power, burner efficiency, turbine efficiencies, shaft topology, losses, propeller loading and physical degradation mapping remain non-identifiable with current evidence. The broader F is useful to expose dependencies and test conservation synthetically; it is not authorised as a calibrated plant model.

## Decision and unresolved-dependency register

| Decision | Evidence / status | Required resolution |
| --- | --- | --- |
| L1A-D1 | Accept restricted formulation and synthetic verification only | No coupled solver or twin claim |
| L1A-D2 | Preserve all Level 0 unit hypotheses; no correction selected | Exact-release station/unit authority or explicit conditional approval |
| L1A-D3 | Retain two-spool F as a candidate, not asserted architecture | Shaft diagram, accessory/electric/gear paths and co-located measurements |
| L1A-D4 | No label-to-physical-parameter map | Original map transformations, coupling and reference normalisation |
| L1A-D5 | No calibration or predictive comparison | Separately approved estimand, training-only protocol and independent confirmation |
| L1A-D6 | Full plant identification blocked; compressor pair recommended | Airflow, burner/turbine states, gas/fuel properties, maps and uncertainties missing |

## Level 1B acceptance gate and exact proposed scope

Level 1B requires new human authorisation. Proposed scope: a small conditional compressor forward/reference calculation and residual comparison against independently supplied steady-state cases, with eta_c and properties supplied externally; maintain the independent shaft/fuel conversion only as an indicator. Do not add combustor/turbine coupling, propeller closure, coefficient inversion or estimation by default.

Before execution, require: (1) approved pressure reference, temperature scale and total-state station definitions, or explicit conditional labels and excluded cases; (2) applicable cp/gamma/efficiency provenance, operating domain and sensitivity ranges; (3) independent reference T2/pressures with uncertainty and no reuse of the same T2 to infer efficiency; (4) prespecified absolute/relative residual tolerances justified by those references, including invalid-domain and near-zero-rise policy; (5) dimensional, conservation, limiting-case and regression checks; (6) if parameters are estimated, a separately approved training-only calibration design, scaled sensitivity rank and noise-informed conditioning criteria; (7) exploratory treatment of exposed M2 tests and separate confirmatory data before validation claims. No arbitrary numerical physical-error threshold is invented here. Failure to obtain references permits synthetic verification only, with physical validation explicitly blocked.

## Verification, tolerances and reproduction

Seven isolated MATLAB files implement scalar component identities, a residual evaluator, invented algebraic fixture, central differences, assessment, tests and runner. No dataset reader, production solver or fitting exists. Synthetic constants in `fixture.m` are all explicit assumptions: cp_a=1005, gamma_a=1.4 (generic air illustration, consistent with NASA's approximate gamma); cp_g=1150, gamma_g=1.33, L=43e6, hf=0, Tr=298.15 and all efficiencies/losses are chosen demonstration values, not original-plant constants or sourced fuel properties. Full fixture vectors and full-precision singular values are retained in the companion evidence JSON.

Actual results: MATLAB R2024a Update 9: **11 new + 12 Level 0 passed**, zero failed/incomplete. Python 3.13.11/pytest 9.0.2: **128 passed**, one pre-existing runpy warning, 39.10 s. Both processes exited zero before recovery. Initial sandbox MATLAB startup failed accessing existing graphics state; elevated invocation completed successfully without configuration changes. Recovery performed no repeat execution.

Fixture T2=604.2927482 K, T3=1278.9457902 K, T4=1014.7400397 K, T5=839.1095293 K, Po=1.998942969 MW; apparent fuel ratio=.232435229. Maximum scaled balance=4.6566129e-16. This is an internally constructed admissible identity case, not independent plant validation.

Test tolerances: hand temperatures 1e-10 K, hand work and shaft identities 1e-7 J/kg or W, dimensionless identities 1e-12, overall raw residual magnitudes <1e-6 in their respective component units, scaled balance <1e-12, numerical derivative error <1e-7, product invariance <1e-8 W, product singular ratio <1e-12. Rank threshold is 1e-8 times largest singular value; sensitivity contrast requires >100 condition-number ratio. Dimensional tests use manually entered SI exponent algebra, not a general parser or proof of source units. Limits concern forward, finite scalar, nonnegative-power operation only; zero fuel/shaft speed is rejected by the coupled evaluator. Zero pressure change is supported by the isolated component function; inverse efficiency then remains undefined.

Scaling is explicit and non-statistical: F scales `(300,1e6,10,1e6,1e7,1000,1e6,1000,1e6,1e6,1e6)` in corresponding residual units; h scales `(300,1000,1e6,1e5,1e4)`; state scales `(300,1000,1e6,1000,1e6,1000,1e5,10,10,1e6,1e6,1e6,1e6)`; unknown parameter scales seven ones followed by `(1e4,2e4)` W. Jacobian columns perturb z by step*scale; rows divide by stated scales. These choices affect singular magnitudes and conditioning, not exact rank; they are not uncertainty weights.

Reproduce from repository root only when separately needed, using a fresh output directory:

```powershell
$run = 'artifacts/m3-level1a-' + [guid]::NewGuid().ToString('N')
& 'C:\Program Files\MATLAB\R2024a\bin\matlab.exe' -batch "addpath('matlab/m3_level1a'); run_verification('$run');"
& .\.venv\validation\Scripts\python.exe -B -m pytest -p no:cacheprovider -ra tests research_framework/tests/m3
```

Original verification output: `artifacts/m3-level1a-v1/matlab/verification.json`; baseline: `artifacts/m3-level1a-v1/before.json`. Tracked [evidence](m3-level1a-evidence-v1.json) preserves output and audit results independently of ignored run directories. M2 experiments, budget, registry, partitions and final-test results were not rerun or fitted. Level 1A acceptance means the requested bounded mathematical assessment is complete, including a negative identifiability finding; physical identification and Level 1B acceptance remain blocked on the listed evidence.
