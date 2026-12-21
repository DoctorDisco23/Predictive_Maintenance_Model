# Naval Propulsion Predictive Maintenance Research

See the [benchmark infrastructure](docs/benchmark-infrastructure.md) and [execution log](docs/m2-execution-log.md) for the statistical reference study.

This repository preserves a static condition-estimation prototype, legacy demonstrations and M3.2 parameter infrastructure for future propulsion modelling and diagnostic research.

| Area | Current implementation |
| --- | --- |
| [Legacy Python](legacy/README.md) | Random Forest regression for compressor condition from static records, SHAP model attribution, maintenance-text   utilities and a terminal demonstration. |
| [Legacy dashboard](legacy/dashboard/) | Archived React/Vite demonstration with locally generated sample telemetry. |
| [Dataset infrastructure](docs/data-foundation.md) | Canonical schema, integrity-checked loader and grid profiler for the two UCI 316 condition coefficients. |
| [Experimental protocol](docs/experimental-protocol.md) | Versioned partitions, manifest checks, feature policies and metrics for future simulator-based coefficient estimation. |
| [M3.2 research framework](research_framework/) | Provisional parameter configuration, schema, unit and provenance validation code, and focused tests. |
| [Dataset provenance](docs/dataset-provenance.md) | Byte-verified UCI 316 simulator output, variable dictionary, published unit ambiguities and conflicting licence notices. |

Physical simulation, residual-based diagnostics and calibrated uncertainty are planned research. Validated remaining useful life prediction would require time-indexed degradation and failure evidence. A synchronised digital twin would require a validated model and integration with timestamped physical telemetry.

See the [research direction and validation plan](docs/project.md) for the proposed architecture, milestone sequence and evidence required for future claims.

M2.2–M2.3 validated the preserved dataset and ran the dataset and existing M3.2 test suites. See the [validation record](docs/data-foundation.md) for commands, dependency versions and results.

M2.4 generated and verified all 21 protocol folds before model fitting. See the [protocol](docs/experimental-protocol.md) for the exact assignments and reproduction commands.
