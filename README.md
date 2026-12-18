# Naval Propulsion Predictive Maintenance Research

This repository preserves a static condition-estimation prototype, legacy demonstrations and M3.2 parameter infrastructure for future propulsion modelling and diagnostic research.

| Area | Current implementation |
| --- | --- |
| [Legacy Python](legacy/README.md) | Random Forest regression for compressor condition from static records, SHAP model attribution, maintenance-text utilities and a terminal demonstration. |
| [Legacy dashboard](legacy/dashboard/) | Archived React/Vite demonstration with locally generated sample telemetry. |
| [M3.2 research framework](research_framework/) | Provisional parameter configuration, schema, unit and provenance validation code, and focused tests. |
| [Dataset](docs/dataset-provenance.md) | Preserved operating-condition grid with provenance, redistribution terms and authoritative units still to resolve. |

Physical simulation, residual-based diagnostics and calibrated uncertainty are planned research. Validated remaining useful life prediction would require time-indexed degradation and failure evidence. A synchronised digital twin would require a validated model and integration with timestamped physical telemetry.

See the [research direction and validation plan](docs/project.md) for the proposed architecture, milestone sequence and evidence required for future claims.

M1.3 preserved source and data through byte and Git checks. Project code and tests were outside the migration's execution scope.
