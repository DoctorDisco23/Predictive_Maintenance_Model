# M3 Level 0 conditional consistency results v1.0.0

Completed 19 December 2026 under the bounded authorization following the engineering design review. **The calculator is implemented and mathematically verified; it is not physically validated.** No original-simulator reconstruction, physical identification of kMc/kMt, official model fitting, component calibration, feature selection, benchmark evaluation, dynamics or fault diagnosis was performed.

Implementation commit: `d7258f10ad0cce0a7d66c8e15920ede109f7a1ba`, on `development/m2-data-foundation`; starting HEAD `42754fd713248fc4374ebcc7d7af6e7e381844f9`. [Physical contract](m3-physical-contract-v1.md), [source-resolution register](m3-source-resolution-v1.md), [prospective feature specification](m3-physics-feature-spec-v1.md) and [machine-readable evidence](m3-level0-evidence-v1.json) accompany the implementation. The latter retains full MATLAB summary statistics, all 12 explicit scenarios, source/artifact hashes, environment and verification counts. These documents supplement the preserved engineering review; they do not rewrite it.

## Verified versus unresolved sources

The focused source investigation recovered public author-uploaded R5 article text, strengthening evidence for the previously proposed interpretations; see the source register's single evidence capsule and exact section/page references. Its PDF could not be retrieved, so OCR equation layout was not accepted as implementation authority. R3 remains body-restricted; the newly checked institutional copy exposes only metadata/DOI. R7 and the governor study have indexed institutional descriptions but no accessible full text recovered in this bounded search. Institutional contact listings for Andrea Coraddu and Ugo Campora are documented, with direct-versus-indexed access limitations. Nobody was contacted.

Exact-release unit/station definitions, map transformations, compressor efficiency coupling, simulator/export source and commercial-use licensing remain unresolved. Related-paper conventions are not automatically this release's conventions. No new component, fuel, gear or efficiency constant was taken from those papers. No rights were inferred from public article availability.

## Scope and declared assumptions

The additive MATLAB implementation is in `matlab/m3_level0/`. It accepts exactly T1, T2, P1, P2, GTT, GTn and mf. The Python interchange script verifies the preserved CSV SHA-256 `de0ea69da1efaab8b9655ffed828547d10dd68c1fb8c6e0163e6a988def393a6`, selects those seven predictors without changing their values and exports no labels, propeller channels or operating-group metadata. The original 11,934×18 payload was not modified. The separately versioned JSON measurement contract covers all 18 variables, including their immutable raw-value references and excluded fields.

All 12 scenarios are explicitly P assumptions: two shared temperature conventions (raw K / published C), two torque scales (raw N m / published kN m) and three pressure/state choices (absolute total / gauge total with an illustrative 101325 Pa reference / absolute static-unconverted). Properties are gamma=1.4, cp=1005 J/(kg K), LHV=43 MJ/kg. The compressor reference is adiabatic, calorically perfect and based on total enthalpy; specific work excludes unmeasured accessory/bearing work. GTT/GTn co-location and fuel-only chemical-energy denominator are assumed explicitly. No scenario is promoted to verified fact or ranked against kMc/kMt. The static-unconverted scenarios exclude total-state thermodynamic calculations rather than invent Mach numbers.

Implemented quantities are explicit SI conversions, compressor pressure ratio, temperature rise, ideal isentropic outlet temperature, apparent compressor isentropic efficiency, conditional compressor specific work, shaft angular speed/power, illustrative fuel-energy rate and apparent shaft/fuel-energy ratio. Formulas, domains, units and limitations are fully specified in the physical contract. Efficiencies above one remain visible; invalid-domain values are NaN/JSON null with reason/count records. Propeller torque, turbine/combustion/gearbox/hull closure, dynamics and degradation inversion are absent by design.

## Executed verification

| Check | Actual result | Meaning / limits |
| --- | --- | --- |
| MATLAB availability | 24.1.0.3303086 (R2024a) Update 9 started and executed successfully | Initial sandbox launch failed reading existing `graphicsState.bin`; authorized elevated batch access resolved it. No installation or environment reconfiguration |
| New MATLAB deterministic suite | **12 passed, 0 failed, 0 incomplete** | Two independent hand-reference examples; conversion round trips; dimensional scaling; isentropic/no-compression/zero-energy limits; invalid/nonfinite/overflow cases; state/shaft exclusions; hypothesis visibility; vectorization; target/schema rejection; null encoding/overwrite refusal |
| Existing Python + new interchange regression | **128 passed**, 0 failed, **1 existing runpy warning**, 25.53 s | Original 124 cases plus four new interchange/contract tests. Existing estimator tests use toy fixtures; no official-grid estimator fit or M2 experiment execution |
| MATLAB/Python return checks | **Passed:** nine hand-reference quantities, units, scenario identities, all 12×11,934-row summary denominators and null exclusions | Transport/arithmetic verification, not an independent plant reference |
| Full-grid calculator execution | **11,934 rows × 12 fixed scenarios completed** | Descriptive transformation only, no selection/calibration or target inputs |
| Preservation audit | All **771** M2 inventory entries match file-presence/SHA-256 records | Byte audit only; no M2 audit-script rewrite or reproduction run |

The hand examples are deliberately synthetic: (1) `pi=128`, gamma=7/5, T1=300 K, T2=1425 K gives ideal T2s=1200 K, eta=.8 and specific work=1,130,625 J/kg; (2) published C/kN m inputs with `pi=8`, gamma=3/2, cp=1000 and LHV=40 MJ/kg give ideal T2s=600 K, eta=.75, work=400,000 J/kg and shaft/fuel ratio π/40. These independently tractable identities validate equations/conversions, not real propulsion performance.

Serial run artifacts are retained under `artifacts/m3-level0-v1-d365f84ce341498cbee4e63fd1ec2a79/`: `input.json`, `matlab-verification.json`, `calculation/summary.json` and `calculation/interchange-result.json`. This ignored directory is local evidence; the tracked evidence JSON contains its digests and the complete summary, so descriptive conclusions remain reviewable without the ignored files. Reproduction commands in the contract use a new output namespace and reject overwrite.

## Complete-grid descriptive findings

Each thermodynamic table row below applies to both torque choices; there are no finite-domain failures in the eight total-state scenarios. Counts always refer to 11,934 rows, not independent field observations.

| Temperature hypothesis | Pressure hypothesis (total states assumed) | Compressor ratio range | Ideal outlet T range, K | Apparent compressor eta min / mean / max | Count eta>1 |
| --- | --- | --- | --- | --- | ---: |
| Raw K | Absolute bar | 5.839679–23.186373 | 476.826929–707.064456 | .728328 / .805944 / .873741 | 0 |
| Published C | Absolute bar | 5.839679–23.186373 | 929.067469–1377.670901 | 1.419101 / 1.570332 / 1.702431 | 11,934 |
| Raw K | Gauge bar +101325 Pa | 3.401492–12.009074 | 408.599689–585.900379 | .465290 / .545414 / .616006 | 0 |
| Published C | Gauge bar +101325 Pa | 3.401492–12.009074 | 796.130957–1141.590270 | .906589 / 1.062706 / 1.200249 | 7,931 |

Temperature rise is **252.442–501.094 K**, mean **358.215331 K**, under either common temperature offset. At assumed cp=1005, specific work is **253,704.21–503,599.47 J/kg**, mean **360,006.407726 J/kg**, in all total-state scenarios. This invariance is arithmetic, not additional physical evidence. The four static-unconverted scenarios report all 11,934 compressor pressure-ratio/ideal-temperature/efficiency/work results excluded, with null statistics and explicit reasons; they retain valid conversions, temperature differences and independent shaft/fuel quantities.

| Torque hypothesis, same-shaft assumption | Shaft power range, MW | Mean shaft power, MW | Apparent shaft/fuel ratio min / mean / max | Count ratio>1 |
| --- | --- | --- | --- | ---: |
| Raw N m | .035569158–27.140010032 | 7.872392335 | .010171915 / .204137061 / .370315896 | 0 |
| Published kN m | 35.569157613–27,140.010031570 | 7,872.392334758 | 10.171914634 / 204.137061076 / 370.315895546 | 11,934 |

This shaft table applies to all temperature/pressure/state choices. Illustrative mf×LHV spans **2.924–78.776 MW**, mean **28.484905732 MW**. Full-grid maxima need not occur on the nominal `(1,1)` rows quoted in the earlier review; no nominal-label subset was used here. The apparatus computes ratios of paired observations, not ratios of independently selected extrema.

The absolute-total/Celsius combination violates the apparent adiabatic compressor-efficiency bound throughout this grid. Published-kN m/co-located-rpm and the declared LHV yield shaft/fuel ratios above one throughout. Those are incompatibilities of conjunctions of assumptions. Gauge pressure changes the temperature inference materially, demonstrating why plausible values alone cannot settle temperature scale or pressure reference. Even raw-K/raw-N m consistency does not verify stations, properties or physical fidelity. No failure rates, calibrated uncertainty, hypothesis probabilities or maintenance limits are inferred from these counts.

## Claim limits and exact next authorization decisions

Whole-grid descriptions use exposed M2 cases and are exploratory evidence. Future methods informed by these findings cannot claim that those same M2 tests remain untouched confirmation. No association with target coefficients or predictive utility was examined; the feature specification remains documentation only.

Before authorizing a physics-informed estimator, the human must approve: (1) exact estimand and allowed conditional/source-verified assumptions; (2) a fixed indicator/input/invalid-case policy, explicitly recognizing redundant transforms; (3) original fold-local training-only preprocessing and any calibration, prespecified validation selection/candidate budget and unchanged M2 metrics/evidence; (4) exploratory status for matched exposed-test comparisons; and (5) genuinely independent confirmatory evaluation requirements before stronger claims. No approval is implied by passing mathematical tests.

Before Level 1, additionally adjudicate pressure/temperature stations and torque/speed pairing or approve explicit conditional claim limits; fix a closed and identifiable forward boundary with sourced applicable properties/efficiency references; provide independent steady-state reference cases and acceptance tolerances; and review parameter/measurement uncertainty versus model discrepancy. Physical kMc/kMt identification still requires exact-release map transformations, efficiency coupling, nominal normalization and sufficient component closure; it remains outside scope. Full plant reconstruction, fault diagnosis, dynamics, RUL and digital-twin claims require separate evidence and authorization.

The original framework/YAML, legacy, dataset/ZIP, M2 scientific definitions, registry/partitions, results and budget ledgers remain preserved. Migration branch HEAD is unchanged. The unrelated README modification and previously untracked design-review report remain untouched and excluded from this work package's commits. Only this package's additive files and explicitly requested checkpoint update are committed locally; there are no remote operations or communications. Stop at this completed bounded package.
