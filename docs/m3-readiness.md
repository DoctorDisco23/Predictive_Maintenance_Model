# M3 readiness for human engineering review

## Existing physics framework inventory

The preserved research_framework package is version 0.1.0. Its YAML groups are solver, simulation, shaft, actuator, gas_turbine, propeller, hull, control and degradation_hooks. Values are provisional assumptions. Parameter stores numeric or categorical values, declared unit, provenance, optional source, uncertainty, bounds and notes. ParameterSet exposes group lookup and unit, bound and provenance validation. YAML/dictionary loaders reject malformed schemas.

Provenance labels are assumed, sourced, calibrated and experimentally_fitted. The framework's validated flag indicates a metadata category, not independent experimental confirmation. Unit checking recognises declared strings and exact matches; it is not a dimensional-analysis or conversion engine. Errors distinguish missing parameters, schema/type/bounds failures, provenance errors, unit inconsistency, state constraints and unimplemented physics. Existing tests cover provenance/configuration, parameter schema and units. No propulsion equations, dynamics solver, physical observer or synchronized asset model has been implemented.

## Candidate subsystem decomposition

Potential modelling domains are compressor, combustion and turbine expansion, gas-generator shaft, power-turbine shaft, reduction gearbox, propeller load, controllable-pitch propeller, vessel operating condition and sensor observation. These boundaries are proposals for review. A steady-state reduced-order model may be more supportable than detailed dynamics given the available observations.

## Dataset-to-physics mapping

Names and published scales follow the [verified dictionary](dataset-provenance.md). Relevance identifies a possible modelling connection. It does not establish calibration, sensor location or a usable physical boundary condition.

| ID | Published quantity and scale | Candidate relevance and evidence required |
| --- | --- | --- |
| lp | Lever position, unspecified | Control demand. Need lever calibration, schedule and fuel/pitch control laws. |
| v | Ship speed, knots | Vessel operating condition. Need water-relative speed convention and environmental/load assumptions. |
| GTT | Gas turbine shaft torque, kN m | Power shaft. Verify numerical torque scale and measurement location before power calculations. |
| GTn | GT revolutions, rpm | Output shaft. Need shaft definition and transmission relationship. |
| GGn | Gas generator revolutions, rpm | Compressor/HP turbine shaft. Need component maps and shaft coupling. |
| Ts | Starboard propeller torque, published kN | Propeller load. Force unit conflicts with torque name; unit and scaling unresolved. |
| Tp | Port propeller torque, published kN | Port load. Same ambiguity; identical columns do not establish physical redundancy. |
| T48 | HP turbine exit temperature, published °C | Expansion/observation boundary. Confirm scale, station and averaging convention. |
| T1 | Compressor inlet temperature, published °C | Ambient boundary. Constant 288 suggests a scale question; kelvin remains an inference. |
| T2 | Compressor exit temperature, published °C | Compressor energy observation. Confirm scale and total/static convention. |
| P48 | HP turbine exit pressure, bar | Expansion state. Need absolute/gauge and total/static conventions. |
| P1 | Compressor inlet pressure, bar | Ambient inlet. Constant 0.998; need reference and inlet-loss assumptions. |
| P2 | Compressor exit pressure, bar | Compressor state. Need pressure convention and station definition. |
| Pexh | Exhaust gas pressure, bar | Exhaust boundary. Need reference and downstream loss model. |
| TIC | Injection control, percent | Controller signal. Need actuator calibration and relation to fuel/pitch schedules. |
| mf | Fuel flow, kg/s | Combustion input. Need fuel properties, heating value and metering assumptions. |
| kMc | Compressor flow multiplier, dimensionless | Map degradation parameter. Need precise map transformation and coupling to efficiency. |
| kMt | Turbine flow multiplier, dimensionless | Turbine-map parameter. Need turbine stages affected and efficiency transformation. |

## Missing physical information

The repository supplies a numerical operating grid, published channel labels and a provisional parameter schema. It does not establish authoritative compressor/turbine maps, efficiencies, gear ratios, shaft inertias, propeller geometry or pitch characteristics, fuel/fluid properties, sensor calibration, complete ambient boundaries or simulator control laws. Some provisional YAML values address these concepts but require evidence before use. A pressure ratio can be formed only after compatible pressure references are confirmed. External literature and simulator documentation must be assessed before choosing parameters or equations.

## Identifiability concerns

Steady states supply no direct acceleration or time-response evidence for shaft inertia, damping, actuator dynamics or degradation rates. Component losses and efficiency changes may compensate for one another in equilibrium observations. The grid's fixed inlet conditions, identical propeller channels and limited operating levels constrain distinguishability. A successful inverse regression within one simulator does not prove unique physical parameter identification. Structural and practical identifiability remain open and require a stated model and observation mapping.

## Research questions and hypotheses

1. Does explicit conditioning on operating state reduce error at held-out speeds? The existing failure pattern motivates this hypothesis; it does not establish its mechanism.
2. Which steady-state conservation relations and observation residuals remain defensible after resolving channel units and stations?
3. Can a reduced-order compressor/turbine representation distinguish kMc from kMt without absorbing their effects into unknown efficiencies or control schedules?
4. Can physical consistency constraints improve boundary extrapolation under the same frozen holdouts? Improvement must be measured rather than assumed.
5. What uncertainty sources can be specified from evidence? Model discrepancy, sensor noise and parameter uncertainty require separate justification; deterministic grid residuals alone do not calibrate field uncertainty.

Any future comparison must retain the frozen statistical evidence, splits, metrics and training-only fitting. Additional assumptions, models and evaluation protocols require approval before implementation. Literature-derived parameters need provenance and domain compatibility. Time-dependent prognosis requires new data and a different protocol.

## Statistical evidence relevant to M3

B3 was strongest on random rows, unseen condition pairs and each blocked coefficient region. Its MAEs were far below a grid step in many of those tasks. This establishes a strong simulator interpolation reference. Under pooled operating-point evaluation B0 had the lowest objective, with compressor/turbine MAEs 0.0127451/0.0065000 and only 0.302% joint success. B0's ranking reflects the observed errors of the compared methods under that objective, not useful fault diagnosis.

Each speed contains the same coefficient grid, so B0 sees the same target distribution across operating-point folds and cannot exploit or fail through predictor dependence. More complex methods can incur operating-shift bias and variance. The results are consistent with that possibility but do not isolate whether feature representation, scale, limited speed support, control schedules or simulator structure caused the failures. Asymmetric validation also affects selection. Do not reinterpret the ranking as proof that predictors contain no condition information.

## Required human review

- Approve subsystem boundaries and a steady-state versus dynamic scope.
- Resolve units, stations, pressure references and controller interpretation.
- Approve physical equations and simplifications, parameter sources and provenance criteria.
- Specify how kMc and kMt enter component maps and efficiency relations.
- Review observability/identifiability and acceptable calibration data.
- Approve residual definitions, validation references and uncertainty assumptions.
- Approve comparison governance before examining new model results.

M3 implementation awaits explicit human authorisation. This readiness assessment supplies open questions and evidence boundaries.
