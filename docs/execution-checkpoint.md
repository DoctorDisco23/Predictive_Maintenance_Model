# Execution checkpoint

M2.7A.1 preparation is ready for its final verification and dedicated local commit. Starting HEAD was 46cff0f2bc4f745f085c613b47effeb0eda424cf on development/m2-data-foundation. The unrelated README whitespace edit remains unstaged.

The plan defines 588 validation fits across 21 folds and seven families, with 147 eventual selected configurations. No official fits or final-test experiments have occurred. The engine rejects final-test execution even with its legacy authorisation flag.

Frozen execution uses the operator-supplied commit hash after this preparation commit, exact installed package versions and Python version. Artifacts bind these identities plus the dataset and candidate configuration. Execution and selection share one exclusive lock. Controlled-clock tests cover cumulative exhaustion, restart without refitting, interrupted reservation rejection and environment mismatch. Abrupt termination conservatively blocks automatic resumption. An active fit may exceed the remaining budget. Budget records must be preserved.

Targeted preparation tests passed 12/12. The independent reviewer confirmed the identity-variable correction and found no additional blocking findings in the reviewed mechanisms. The contention test uses nested lock acquisition. Full-size synthetic timing remains an operator action, with commands in benchmark-infrastructure.md. The earlier smoke used 40 training rows and B0 only.

After the dedicated preparation commit, record its full hash and use it for every invocation. Inspect with:
python -m naval_benchmark.validation inspect --revision COMMIT_HASH

Before official fitting, an operator must approve the synthetic timing budget and review the estimated study cost. Run progress, run and select commands as documented. Preserve the README edit and all artifact/budget records. Do not enable final-test execution. M2.7A execution, registry freezing, M2.7B, analysis and closure remain pending.
Final gate: full regression collected 121 and passed 121, with zero failures, skips or reported warnings. pip check passed. Dataset hash, preservation branch and protected files matched their baseline.

Full-size synthetic timing completed on the frozen d6ac46bb93a14c49e89d5ecb42d197e826377b8a implementation. Evidence is artifacts/synthetic-timing-0c6759bec63f48e49cf0575a9977585c/timing.json (ignored, retained). Command: .venv/validation/Scripts/python.exe -B -m naval_benchmark.timing. Measured command wall time 191.263 seconds, 17 sampled fits, 10,593 training rows, 2,340 prediction rows, 16 predictors and one compute thread. Sampled per-candidate totals: B0 0.242s, B1 0.237s, B2 0.373–0.455s, B3 0.430–0.553s, B4 0.604–0.680s, B5 41.313–69.161s and B6 1.109–2.939s.

The existing conservative estimator projects 6,483.587 seconds (108.06 minutes) for 588 validation candidates, including sampled preprocessing, fit, prediction and simple artifact publication. RF contributes 96.83 minutes. A configuration-aware RF approximation assigns 41.313/69.161/63.938/69.161s to the four configurations (the unsampled depth-12 leaf-1 candidate conservatively uses the observed maximum), yielding about 85.25 RF minutes and roughly 96.5 validation minutes with conservative costs for other families. These are extrapolations at the largest training size, not official runtimes or confidence bounds. Real grid targets, smaller folds and unsampled configurations can materially change costs. Full benchmark metrics, identity checks, repeated provenance and larger result serialization are additional overhead. An illustrative 10–25 percent contingency raises the conservative validation projection to 119–135 minutes; this allowance is a planning assumption. The 147 final fits would add roughly 26 minutes under worst sampled per-family costs before further overhead.

NO-GO for the unchanged cumulative 90-minute validation-plus-final budget. The smallest non-methodological adjustment is operator approval of a larger compute budget, provisionally 180 minutes for primary validation plus final evaluation, subject to measured runtime monitoring. This changes no estimator grid or split. No adjustment has been implemented. The 69.161-second largest sampled candidate illustrates active-fit overrun risk; it is not a hard maximum. No official fitting, selection or final-test execution occurred. README modification preserved.

## Approved budget amendment and operator execution
The operator approved a cumulative primary-study budget of 180 minutes (10,800 seconds), replacing 90 minutes. Only the budget was amended. Future final-test execution must consume the same primary-study allowance; it remains disabled. Existing budget records must be retained. No official fitting was executed for this amendment.

Copy these commands into PowerShell from the repository root after the amendment commit:

```powershell
Set-Location 'C:\Engineering\01_Active_Projects\Predictive_Maintenance_Model'
& .\.venv\validation\Scripts\Activate.ps1
$python = ".\.venv\validation\Scripts\python.exe"
$revision = git log -1 --format=%H -- naval_benchmark/validation.py
if ((git rev-parse HEAD) -ne $revision) { throw "Use the frozen amendment revision" }
if ((git branch --show-current) -ne "development/m2-data-foundation") { throw "Wrong branch" }
if ((git rev-parse migration/preserve-local-baseline) -ne "0e64a6400585ae295cd850924fdbdece8a7d72f3") { throw "Preservation mismatch" }
if ((Get-FileHash navalplantmaintenance.csv).Hash -ne "DE0EA69DA1EFAAB8B9655FFED828547D10DD68C1FB8C6E0163E6A988DEF393A6") { throw "Dataset mismatch" }
& $python -B -m naval_benchmark.validation inspect --revision $revision
if ($LASTEXITCODE) { throw "Frozen plan verification failed" }
& $python -B -m naval_benchmark.validation run --revision $revision
if ($LASTEXITCODE) { throw "Execution stopped with an error; preserve artifacts" }
& $python -B -m naval_benchmark.validation progress --revision $revision
if ($LASTEXITCODE) { throw "Artifact verification failed" }
```

The runner tolerates the unrelated README edit while rejecting changes in execution source, plan or dependency pins. Record $revision and reuse it verbatim across sessions. For safe interruption, press Ctrl+C once and wait for the current candidate and budget reservation to close. Resume using the identical run command. Do not delete or reset budget records. An active fit may exceed the remaining allowance.

Progress verifies reusable artifacts and prints a count. Completion requires exactly 588/588, exit code zero, and no unresolved failure records. Budget exhaustion exits normally with an incomplete count, so exit code alone is insufficient. Run and selection use a shared exclusive lock. An abandoned lock or open reservation requires manual review before recovery; preserve both and stop. Automatic recovery is limited to cleanly interrupted invocations. Corruption, identity mismatch or partial publication must be reviewed, never overwritten. These commands do not select configurations or enable final tests.

## M2.7 selection checkpoint
Official validation artifacts were independently verified 588/588 under revision 7dafc9ad84d676355332c2c90bb8203519316487. Existing closed budget consumption is 996.530021300001 seconds; remaining primary compute allowance is 9803.469978699999 seconds. All 147 deterministic family/fold selections were generated and independently recomputed using the frozen candidate order and 1e-12 tolerance. Registry: docs/selected-registry.json. Canonical and file SHA-256: 6080110211d4ff40987692d2ef4b7927ee811cf07d525f61c5bc94745ed3cf29.

Continuation is blocked by the existing execution identity model. validation.main requires HEAD == --revision; execute requires every persistent budget identity to equal that execution revision and environment. Final-test execution is unconditionally disabled in engine.evaluate. Enabling it safely requires new committed code, hence a different execution revision, which the existing budget identity cannot accept. Committing this selection also changes HEAD. Per the current operator instruction, no identity check was weakened and validation was not repeated.

Minimum corrective action requires an explicitly reviewed continuation mechanism recording the validation origin revision, the immutable registry checksum and the distinct final-execution revision, while summing the original budget records unchanged. This is pending operator direction. Final tests completed 0/147; scientific analysis and M2.7 closure pending. No primary test predictions, test metrics or secondary ablations were generated. README edit preserved.

## Frozen primary final execution
Implementation commit 6a4c03a44e54902e6301a8b09feb1f263f50ea25 implements the authorised registry continuation. Validation origin remains 7dafc9ad84d676355332c2c90bb8203519316487; registry SHA-256 remains 6080110211d4ff40987692d2ef4b7927ee811cf07d525f61c5bc94745ed3cf29 (preserved in e38bc656970415be5bccc6c1db8dfdbf7225d94f). Primary counts: 588/588 validation and 147/147 final results independently reverified. Original validation artifacts and budget records were preserved unchanged.

Exact ledger consumption is 996.530021300001 + 224.4425454000011 = 1220.9725667000021 seconds, leaving 9579.027433299998 seconds. Console timing differs slightly because it is sampled after reservation publication; ledger values are authoritative. Final continuation manifest is artifacts/m27-final/continuation.json; artifacts and verification transcript are under that directory. Source analysis: scripts/m27_analysis.py; outputs: artifacts/m27-analysis (full-precision tables, summaries, PNG/SVG figures). Report: docs/baseline-experimental-results.md. Secondary ablations are deferred. No M2.8 work authorised or performed.

Implementation regression: 124 passed with one RuntimeWarning from the deliberate runpy pre-import entrypoint test. pip check passed. Independent read-only review confirmed the revised continuation entrypoint and identity controls. Analysis review findings were corrected before publishing regenerated outputs. Dataset, registry, scientific definitions and preservation branch verified. README whitespace edit remains uncommitted. Use the stored final revision in its checkout to verify with python -m naval_benchmark.final verify --revision 6a4c03a44e54902e6301a8b09feb1f263f50ea25; later documentation commits are not authorised fitting revisions. Analysis can be rerun from the closure revision with python scripts/m27_analysis.py without fitting.

## M2.8 phase closure
Verified starting closure commit 1c2ede133259cedea2a8090208bfe18024ab8180. scripts/m28_audit.py read-only verified all 588 validation and 147 final artifacts. docs/m2-artifact-inventory.json records file checksums and identities. Dataset, registry, frozen definitions, legacy and preserved framework matched their boundaries. Preservation HEAD remains 0e64a6400585ae295cd850924fdbdece8a7d72f3. Regression: 124 passed, 0 failures, 0 skips, 1 existing runpy warning. pip check passed. No fitting or experiments rerun.

docs/m2-reproduction.md covers workflows, scientific decisions and interpretation. docs/m3-readiness.md covers inventory, candidate subsystems, all 18 variable mappings, missing physical evidence, identifiability, research questions, actual statistical findings and human review. M2.8 follows the original phase closure/M3 readiness roadmap. README update and clean-tree acceptance have an explicit exception: preserve the unrelated README edit uncommitted, with status links in project.md. Budget remains 1220.9725667000021 seconds consumed. Secondary ablations deferred. M3 requires explicit human engineering approval.
