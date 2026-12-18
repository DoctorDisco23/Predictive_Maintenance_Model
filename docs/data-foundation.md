# Dataset infrastructure and validation

## Environment

The dataset package uses the Python standard library and can be imported from the repository root. For tests, use a project-local environment with Python 3.10 or newer. To reproduce the tested Windows setup with an available CPython 3.13.11 interpreter, run these commands from the root, substituting the interpreter path as needed.

```powershell
& <python-path> -m venv .venv/validation
.\.venv\validation\Scripts\python.exe -m pip install pytest==9.0.2 PyYAML==6.0.3
```

Validation used 64-bit CPython 3.13.11 from a portable NuGet distribution under the ignored `.venv/` directory. The Python launcher found no existing interpreter. Versions recorded in the isolated environment were pip 25.3, pytest 9.0.2, PyYAML 6.0.3, colorama 0.4.6, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0 and Pygments 2.21.0.

## Load and inspect

```python
from naval_data import PREDICTOR_NAMES, TARGET_NAMES, load_dataset

dataset = load_dataset("navalplantmaintenance.csv")
predictors = dataset.predictors  # Columns ordered by PREDICTOR_NAMES
targets = dataset.targets       # Columns ordered by TARGET_NAMES
```

Pass an explicit path. The loader hashes the bytes it parses and defaults to the official SHA-256. Deliberate fixtures can use `verify_integrity=False` while keeping field validation active. Each nonempty dataset must have exactly 18 numeric, finite values per row. Invalid field errors include a row and, where applicable, a canonical column. Values retain their raw scale. See the [schema](../naval_data/schema.py) for roles and aliases and the [dictionary](dataset-provenance.md) for published unit ambiguities.

```powershell
.\.venv\validation\Scripts\python.exe -B -m naval_data navalplantmaintenance.csv
```

The profiler reports dimensions, repeats, constants, identical columns, operating points, coefficient levels and grid coverage as JSON. Missing and non-finite values are rejected before a profile is emitted. Coefficients must fit their published ranges and 0.001 grid before the profiler uses integer thousandths for grouping. Valid partial fixtures can be compared with the official grid using `--skip-hash-check`. Grid completeness checks the exact observed lever–speed pairs and condition combinations, including repeated and unexpected coordinates.

## Validation record

```powershell
# Repository root
.\.venv\validation\Scripts\python.exe -B -m pytest -p no:cacheprovider -ra -W default tests

# research_framework directory
..\.venv\validation\Scripts\python.exe -B -m pytest -p no:cacheprovider -ra -W default tests/m3
```

| Suite | Collected | Passed | Failed | Skipped | Warnings reported |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dataset infrastructure | 19 | 19 | 0 | 0 | 0 |
| Existing M3.2 configuration, provenance and unit tests | 32 | 32 | 0 | 0 | 0 |

The official artifact profiled as 11,934 × 18 with zero missing, non-finite, or duplicate rows. `T1` (288) and `P1` (0.998) are constant, `Ts` and `Tp` are identical, and lever and speed are one-to-one across the nine operating points. Each point has all 1,326 coefficient pairs. Observed ranges are 0.950–1.000 for `kMc` and 0.975–1.000 for `kMt`, with 51 and 26 levels respectively. The profiler found zero missing, unexpected, or repeated grid cells.

The successful M3.2 tests verify existing configuration, unit and provenance behaviour. Physical model capability, field generalisation and temporal degradation are outside these tests. The [research plan](project.md) identifies the split types required for a later simulation-based condition-estimation benchmark.
