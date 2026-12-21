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

## Authorized bounded M3 Level 0 package — 19 December 2026

Following docs/m3-engineering-design-review.md, the human explicitly authorized targeted primary-source investigation, a versioned measurement/assumption contract, an additive MATLAB Level 0 conditional-consistency calculator, deterministic verification, descriptive fixed-scenario outputs, a documentation-only feature specification, this checkpoint update and local commits. This authorization does not extend to Level 1, full reconstruction, official predictive fitting, map calibration, dynamic simulation, diagnosis, degradation inversion or final-test execution. Earlier hold language remains applicable beyond this bounded exception.

Implementation commit: d7258f10ad0cce0a7d66c8e15920ede109f7a1ba. Additive code/config/tests: matlab/m3_level0, scripts/m3_level0_interchange.py, tests/test_m3_level0_interchange.py. Documents: docs/m3-physical-contract-v1.md, docs/m3-source-resolution-v1.md, docs/m3-physics-feature-spec-v1.md, docs/m3-level0-results-v1.md and docs/m3-level0-evidence-v1.json. The latter records source/artifact hashes, MATLAB summaries and verification evidence. No preserved original framework or provisional YAML was modified.

R5 author-uploaded article OCR was newly accessible; its PDF failed. R3/R7/governor source access remains incomplete. Exact-release unit/station/map and licence issues remain unresolved, not silently corrected. No author correspondence occurred. The 1.0.0 contract covers all 18 variables; twelve fixed scenarios retain raw-K/published-C, raw-N m/published-kN m, absolute/gauge total-pressure assumptions and static-state exclusions. Constants gamma=1.4, cp=1005 J/(kg K), LHV=43 MJ/kg are explicitly P assumptions. Only seven predictors enter MATLAB; kMc/kMt, propeller loads and operating-group metadata are excluded. No target-dependent selection or calibration occurred.

MATLAB 24.1.0.3303086 (R2024a) Update 9 executed 12 deterministic tests: 12 passed, 0 failed, 0 incomplete. Initial sandbox startup failure reading existing MathWorks user state was resolved with authorized elevated batch execution; no dependency installation/configuration change. Final Python regression: 128 passed (124 existing plus 4 new), 0 failed, 1 existing runpy warning, 25.53 s. Existing estimator regression uses synthetic fixtures; no official-grid fitting was repeated. Python/MATLAB interchange checks passed nine hand-reference quantities plus units, scenario/count/null checks. These are mathematical verification, not plant validation.

Descriptive execution: 11,934 rows across 12 declared scenarios; artifacts/m3-level0-v1-d365f84ce341498cbee4e63fd1ec2a79. Absolute-total/raw-K apparent compressor eta=.728328–.873741; absolute-total/published-C eta=1.419101–1.702431. Gauge-total (explicit illustrative 101325 Pa reference) changes those ranges to .465290–.616006 and .906589–1.200249. Raw-N m conditional shaft/fuel ratio=.010171915–.370315896; published-kN m gives 10.171914634–370.315895546. Above-one results are retained; static-unconverted thermodynamic quantities are excluded with explicit reasons. All are conditional complete-grid exploratory findings, not source-unit adjudication, calibrated efficiencies or estimator evidence.

All 771 M2 inventory file digests matched. Dataset/ZIP/framework/legacy still match preservation boundaries; preservation HEAD remains 0e64a6400585ae295cd850924fdbdece8a7d72f3. M2 ledgers remain unchanged at 1220.9725667000021 s consumed; no allowance is transferred to new experiments. Original README edit and prior untracked engineering review remain untouched and outside these commits. No remote action, messages, commits to preservation branch or history rewrite occurred. A later documentation commit records this closure; its identity is available from git log for docs/m3-level0-results-v1.md.

Stop boundary: package complete. New human authorization is required for any estimator study or Level 1 model, with approved assumptions, identifiable boundary, independent physical references, training-only governance and explicit exploratory status for exposed-M2-test comparisons. Confirmation requires separately withheld independent evidence; prospective registration cannot make examined M2 outcomes untouched again.

## M3 Level 1A bounded completion ? 21 December 2026

Starting HEAD a32e55b6dafa91279ebbcfdcd7f5ede9d66ff91b, development/m2-data-foundation. Explicit human authorisation covers restricted formulation, synthetic verification, documentation and local commit only. Specification/decision register: docs/m3-level1a-spec-v1.md; full numerical evidence: docs/m3-level1a-evidence-v1.json. Seven additive files in matlab/m3_level1a implement no production solver or dataset fitting. Recovered completed invocation: 11 new MATLAB tests and 12 Level 0 tests passed, zero failed/incomplete; 128 Python tests passed, one existing runpy warning, 39.10 s. No verification rerun during recovery.

Synthetic augmented Jacobian rank 16/22 with six local null directions; fixed-parameter state rank 13/13. This supports conditional state recoverability only, not joint parameter identification. Unit/station/shaft/map and independent-reference gaps remain unresolved. Bounded mathematical milestone complete; full plant identification blocked. Level 1B recommendation and prerequisite acceptance criteria are in the specification; no Level 1B execution authorised. All 854 baseline files matched before these two authorised status updates, including all 771 M2 inventory entries and Level 0 artifacts. README edit and untracked engineering review preserved outside commit. Preservation branch unchanged; no remote action.

## M3 Level 1B conditional synthetic acceptance ? 21 December 2026

Starting commit 7cb900c485f27d6785397702970b413e8c41b0a2. Human authorisation and the Level 1A synthetic-only exception permit the isolated compressor reference, demonstration, tests and documentation. Results/decisions: docs/m3-level1b-results-v1.md; hashes/numerical evidence: docs/m3-level1b-evidence-v1.json. One successful elevated MATLAB batch: 7 Level 1B + 11 Level 1A + 12 Level 0 tests passed, zero failed/incomplete; plots/numbers in artifacts/m3-level1b-v1/demo. Python once: 128 passed, one existing warning, 26.68 s. Existing 865 baseline files matched before these append-only status updates, including all 771 M2 inventory entries. Frozen implementations, experiments and unrelated README/review preserved. No calibration, remote action or Level 1C implementation. Physical validation remains blocked; independent compressor-reference validation requires separate authorisation.
