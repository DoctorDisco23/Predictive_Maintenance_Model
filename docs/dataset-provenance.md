# Dataset provenance

## Source and identity

Coraddu, Andrea, Luca Oneto, Alessandro Ghio, Stefano Savio, Davide Anguita and Massimo Figari (2014). *Condition Based Maintenance of Naval Propulsion Plants*, UCI Machine Learning Repository, dataset 316, DOI 10.24432/C5K31K. The citation year is verified. UCI's public donation date and its exported metadata disagree by one day. The [official archive](https://archive.ics.uci.edu/static/public/316/condition+based+maintenance+of+naval+propulsion+plants.zip) contains `UCI CBM Dataset/data.txt` (3,448,926 bytes). M2.1 downloaded it into memory and matched its SHA-256 to the preserved LF payload. [UCI dataset record](https://doi.org/10.24432/C5K31K) · [UCI metadata export](https://github.com/uci-ml-repo/ucimlrepo-data/blob/master/datasets/316.json)

The associated publication is Coraddu et al., *Machine learning approaches for improving condition-based maintenance of naval propulsion plants*, online 25 July 2014 and in volume 230(1), pp. 136–153, in 2016. The separate Strathclyde Version 1.0 deposit was made available in 2018. [Research article](https://doi.org/10.1177/1475090214540874) · [Online publication date](https://eprints.ncl.ac.uk/239577) · [Strathclyde deposit](https://doi.org/10.15129/b34568f2-7f03-47e8-a3e5-5b810b5e354b)

| Preserved artifact | SHA-256 |
| --- | --- |
| `navalplantmaintenance.csv` (LF) | `de0ea69da1efaab8b9655ffed828547d10dd68c1fb8c6e0163e6a988def393a6` |
| `maintenanceofpropulsionsystemdataset.zip` | `caa6edcce5e3c5aee0bcfe1ef883f8d595c378b6c0b7940c74755e1146969bcc` |

Both artifacts match the preservation manifest. The internal CSV in the local ZIP and the official UCI payload have the same SHA-256 as the standalone LF file. Git enforces LF at the standalone path. The ZIP container has its own digest.

## Generation and interpretation

The authors sampled steady-state output from a numerical frigate propulsion simulator. UCI describes gas turbine, hull, propeller, gearbox and controller blocks developed and tuned using experience with similar real plants. The documented CODLAG (combined diesel-electric and gas) arrangement couples a gas turbine to two controllable-pitch propellers via a cross-connected gearbox. Each shaft line also has an electric propulsion motor, and four diesel generators supply electrical power. The gas generator couples the compressor and high-pressure turbine. The low-pressure power turbine supplies output torque. This release varies compressor and turbine condition. The later studies document related or extended model configurations. [UCI dataset description](https://doi.org/10.24432/C5K31K) · [CODLAG model and architecture](https://pureportal.strath.ac.uk/files/81056685/Cipollini_etal_OE_2018_Condition_based_maintenance_of_naval_propulsion_systems_with_supervised_data_analysis.pdf) · [Published model equations](https://doi.org/10.5957/JOSR.58.3.130037)

The 11,934 headerless, whitespace-delimited records form a complete Cartesian grid of nine lever–speed pairs (3–27 knots in steps of 3), 51 compressor levels (0.950–1.000), and 26 turbine levels (0.975–1.000), with 0.001 coefficient spacing. The file contains one row for each grid cell. The compressor coefficient `kMc` scales nominal compressor airflow capacity, and `kMt` scales nominal turbine gas-flow capacity. A coefficient of 1 is nominal. A 0.950 airflow multiplier represents a 5% reduction in the compressor map's flow multiplier. The coupled model can settle at a different operating point, so a 5% multiplier change supplies no general percentage change in plant power, health, or useful life. [Official release and README](https://archive.ics.uci.edu/static/public/316/condition+based+maintenance+of+naval+propulsion+plants.zip) · [Degradation model, §2.3](https://pureportal.strath.ac.uk/files/81056685/Cipollini_etal_OE_2018_Condition_based_maintenance_of_naval_propulsion_systems_with_supervised_data_analysis.pdf)

## Variable dictionary

Identifiers and unit labels for the predictors follow the official `Features.txt`. The release README identifies the two coefficients. The physical model describes their dimensionless multiplier roles. The [executable schema](../naval_data/schema.py) also provides legacy aliases and unit status. [Official archive](https://archive.ics.uci.edu/static/public/316/condition+based+maintenance+of+naval+propulsion+plants.zip)

| Index | ID | Physical variable | Published unit | Role |
| ---: | --- | --- | --- | --- |
| 1 | `lp` | Propulsion lever setting | Unspecified scale | Operating context |
| 2 | `v` | Ship speed | knots | Operating context |
| 3 | `GTT` | Gas turbine output shaft torque | kN·m † | Predictor |
| 4 | `GTn` | Gas turbine output shaft rotational speed | rpm | Predictor |
| 5 | `GGn` | Gas generator shaft rotational speed | rpm | Predictor |
| 6 | `Ts` | Starboard propeller torque channel | kN † | Predictor |
| 7 | `Tp` | Port propeller torque channel | kN † | Predictor |
| 8 | `T48` | High-pressure turbine exit gas temperature | °C † | Predictor |
| 9 | `T1` | Gas turbine compressor inlet air temperature | °C † | Predictor |
| 10 | `T2` | Gas turbine compressor outlet air temperature | °C † | Predictor |
| 11 | `P48` | High-pressure turbine exit gas pressure | bar | Predictor |
| 12 | `P1` | Gas turbine compressor inlet air pressure | bar | Predictor |
| 13 | `P2` | Gas turbine compressor outlet air pressure | bar | Predictor |
| 14 | `Pexh` | Gas turbine exhaust gas pressure | bar | Predictor |
| 15 | `TIC` | Turbine injection control signal | % | Predictor |
| 16 | `mf` | Fuel mass flow rate | kg/s | Predictor |
| 17 | `kMc` | Compressor airflow capacity multiplier | Dimensionless | Target |
| 18 | `kMt` | Turbine gas-flow capacity multiplier | Dimensionless | Target |

† **Unresolved scales.** The UCI propeller torque labels use a force unit. A later related simulator paper lists propeller torque in kN·m, which does not establish the unit in these exact columns. The `GTT` magnitude merits a scale check before calculating physical shaft power. The fixed compressor inlet value 288 is plausible in kelvin, an engineering inference that does not establish the release's temperature scale. Confirm `T1`, `T2`, and `T48` scales before thermodynamic calculations, and confirm pressure references and detailed control-signal conventions for physical use. No conversions are applied. [UCI feature labels](https://archive.ics.uci.edu/static/public/316/condition+based+maintenance+of+naval+propulsion+plants.zip) · [Related simulator, Table 1](https://pureportal.strath.ac.uk/files/81056685/Cipollini_etal_OE_2018_Condition_based_maintenance_of_naval_propulsion_systems_with_supervised_data_analysis.pdf#page=10)

## Licence notices and scientific limits

UCI lists CC BY 4.0, as does Strathclyde for its deposited files. CC BY 4.0 permits redistribution and adaptation, including commercial use, with appropriate credit, a licence reference and disclosure of changes. The README within the UCI download prohibits commercial use and requests citation of the associated paper. These notices conflict. Cite the six creators, dataset title and DOI, retain the notices, disclose changes and cite the associated paper in publications. Commercial redistribution permission needs clarification from the repository or rights holders. [UCI licence listing](https://doi.org/10.24432/C5K31K) · [Bundled README](https://archive.ics.uci.edu/static/public/316/condition+based+maintenance+of+naval+propulsion+plants.zip) · [Strathclyde licence record](https://doi.org/10.15129/b34568f2-7f03-47e8-a3e5-5b810b5e354b) · [CC BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en)

The rows contain simulated operating conditions, with no timestamps, asset identifiers, duty-cycle histories, maintenance events, failure endpoints or censoring. They support static condition-coefficient estimation. Temporal degradation laws, validated RUL, field robustness and calibrated failure probabilities require separate evidence. The grid has no within-cell replicates or measured field prevalence. Two columns are constant, the propeller channels are identical, and lever and speed encode the same regime. A random row split can therefore measure interpolation among adjacent states from the same simulator. [UCI experimental design](https://doi.org/10.24432/C5K31K)
