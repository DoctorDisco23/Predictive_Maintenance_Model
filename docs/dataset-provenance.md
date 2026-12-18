# Dataset provenance

| Preserved artifact | SHA-256 |
| --- | --- |
| `navalplantmaintenance.csv` (LF) | `de0ea69da1efaab8b9655ffed828547d10dd68c1fb8c6e0163e6a988def393a6` |
| `maintenanceofpropulsionsystemdataset.zip` | `caa6edcce5e3c5aee0bcfe1ef883f8d595c378b6c0b7940c74755e1146969bcc` |

Both artifacts match the SHA-256 values in `2026-12-19_Pre_Rebuild.manifest.json`. The ZIP contains one file named `navalplantmaintenance.csv` with the same SHA-256 as the standalone LF file. Git enforces LF for the standalone path so a Windows checkout retains the verified checksum.

The file has 11,934 headerless, whitespace-delimited records with 18 numeric fields each. The ordered names below come from the legacy parser. The file has no timestamps, asset identifiers or run-to-failure labels. The observed grid contains all 11,934 combinations of nine lever positions, 51 compressor coefficients (0.950–1.000), and 26 turbine coefficients (0.975–1.000), once each. These are static operating-condition records. Row order supplies no verified elapsed time or degradation trajectory.

| Positions | Legacy parser column names in order |
| --- | --- |
| 1–5 | `Lever_Position`, `Ship_Speed`, `GT_Torque`, `GT_RPM`, `GG_RPM` |
| 6–10 | `Starboard_Torque`, `Port_Torque`, `GT_Turbine_Exit_Temp`, `Comp_Inlet_Temp`, `Comp_Outlet_Temp` |
| 11–16 | `Turbine_Exit_Pressure`, `Comp_Inlet_Pressure`, `Comp_Outlet_Pressure`, `Exhaust_Pressure`, `Turbine_Control`, `Fuel_Flow` |
| 17–18 | `Compressor_Health`, `Turbine_Health` |

The upstream source, version and citation remain unresolved for these exact files. Redistribution terms and authoritative column definitions and units also remain unresolved. Parser labels, including `RPM`, are local names. Resolve units and conventions against authoritative documentation before converting values or using them in a physical model. Local Git preservation establishes artifact identity only.
