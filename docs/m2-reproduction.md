# Phase M2 closure and reproduction

## Frozen decisions and scientific interpretation

The [protocol](experimental-protocol.md), [baseline specification](statistical-baselines.md) and [results report](baseline-experimental-results.md) are the authoritative scientific records. Four split types answer different questions. Random rows measure interpolation among nearby simulator states. Condition-pair holdout removes exact target pairs across all speeds while retaining neighbouring conditions. Blocked scenarios remove contiguous regions and their buffers; their overlapping scenarios remain separate. Operating-point holdout evaluates transfer across speeds, with interior and boundary tests reported separately.

The target mean is a necessary reference because sophisticated estimators may fail under distribution shift. Its operating-point ranking does not demonstrate useful maintenance decisions. The common target grid across speeds makes its prediction invariant to operating conditions. Causal explanations for the competing estimators' failures remain hypotheses. The M3 readiness document identifies testable research questions without choosing equations.

Frozen decisions include 16 published predictors for the primary study, training-only preprocessing, seven estimator families, candidate order and grids, seed 316, per-fold validation selection, 1e-12 tie tolerance, unchanged original training partitions for final fitting, and all protocol-defined metrics. The budget amendment increased time allowance to 180 minutes without changing methodology. The continuation explicitly separated validation origin, immutable selection registry and final implementation revision. Secondary feature-policy ablations remain deferred. No post-test tuning, field diagnosis, time-dependent degradation or RUL claim is supported.

## Environment and verification

Use CPython 3.13.11 and the dependency pins. Creating a new environment requires an available compatible interpreter. Preserve the existing environment and original artifacts.

```powershell
Set-Location 'C:\Engineering\01_Active_Projects\Predictive_Maintenance_Model'
# For a separate reproduction environment, substitute an available interpreter.
python -m venv .venv/reproduction
.\.venv\reproduction\Scripts\python.exe -m pip install -r docs/benchmark-requirements.txt
$python = ".\.venv\validation\Scripts\python.exe"
& $python -B -m naval_data navalplantmaintenance.csv
& $python -B scripts/m28_audit.py
& $python -B -m pytest -p no:cacheprovider -ra tests research_framework/tests/m3
& $python -m pip check
```

The audit verifies existing artifacts without fitting, reconstructs the manifests and writes docs/m2-artifact-inventory.json. Every prediction file records its configuration and experiment identity. The compact inventory provides SHA-256 values, identities and generation workflows for raw results, budget records, tables and figures. Source files and documentation are tracked. Raw artifacts and plots under artifacts/ remain ignored and must be preserved locally. Recovering an absent result requires its pinned source revision and environment, original dataset, registry and approved execution governance.

## Historical execution commands

These commands document reproduction only. Do not rerun the completed study. In a separately approved reproduction checkout, retain the indicated revision identities and a separate artifact namespace. The original budget and prediction records are immutable evidence.

```powershell
# At the validation origin revision
& $python -B -m naval_benchmark.validation inspect --revision 7dafc9ad84d676355332c2c90bb8203519316487
& $python -B -m naval_benchmark.validation run --revision 7dafc9ad84d676355332c2c90bb8203519316487
& $python -B -m naval_benchmark.validation progress --revision 7dafc9ad84d676355332c2c90bb8203519316487
& $python -B -m naval_benchmark.validation select --revision 7dafc9ad84d676355332c2c90bb8203519316487
# At the final implementation revision, with the registry preservation commit as ancestor
& $python -B -m naval_benchmark.final run --revision 6a4c03a44e54902e6301a8b09feb1f263f50ea25
& $python -B -m naval_benchmark.final verify --revision 6a4c03a44e54902e6301a8b09feb1f263f50ea25
# Closure checkout: regenerate tables and figures from preserved predictions
& $python -B scripts/m27_analysis.py
```

Partition generation and manifest-validation PowerShell commands are in experimental-protocol.md. The published hash-ranking rule fixes ordering independently of random-generator versions. Existing commands reject incompatible revisions, changed execution source and incomplete/corrupted artifacts. They are not generic commands for launching new research from the closure revision.

## Acceptance and boundaries

M2.8 covers audit, reproduction, inventory, decision records and M3 readiness. It implements no physical subsystem. The preserved M3.2 name refers to earlier parameter infrastructure. Unit ambiguities, conflicting commercial-use notices, unavailable original simulator maps and assumptions, simulator-to-field transfer and independent uncertainty calibration remain unresolved. See dataset-provenance.md for source evidence.

The unrelated README edit is deliberately preserved outside closure commits. Status and links are updated in project.md and the checkpoint. This is the sole exception to the requested clean working tree and README update. Human review must resolve M3 modelling choices before implementation.
