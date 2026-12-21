# Final closure record

**Physics-Informed Degradation and Sensor Fault Estimation for Marine Propulsion Systems: A Computational Engineering Study**

The human closure instruction dated 22 December 2026 supersedes previous
roadmaps and engineering authorization gates for this bounded conclusion. The
deliverable is an undergraduate computational engineering research demonstrator.
Earlier milestone documents remain historical records, with their original
scientific findings intact.

## Stage 1: bounded engineering and evidence

Retained: the completed UCI benchmark, frozen registry/partitions, coefficient
interpolation results, failed transfer to unseen operating points, Level 0
physical-consistency investigations, Level 1A balance/rank analysis and Level 1B
conditional compressor reference. No official benchmark or preprocessing fit is
repeated. Historical evidence is distinguished from closure verification.

Inspection found no pre-existing degradation/bias estimator or operational
fault discriminator. Closure therefore adds only a small two-parameter linear
least-squares inverse of the existing compressor equation. It estimates constant
efficiency and outlet sensor bias, reconstructs one temperature state and the
measurement, and demonstrates structural non-identifiability. Five bounded
synthetic cases reuse existing pressure ratios 2/4/8 and reference properties.
No dynamic health evolution, machinery fault classifier or UCI parameter inversion
is claimed. See [execution instructions](../../matlab/final_demo/README.md).

## Stage 2: final communication and release preparation

The final README, eight-page technical report, portfolio summary, architecture
diagram, interview brief, curated evidence and release notes replace the earlier
roadmap as the entry points. The two investigations stay separate; the physics
demonstration does not explain away or repair the UCI transfer failure.

Cancelled permanently within this project: all remaining milestone proposals,
thermodynamic digital twin construction, additional ML models and feature-policy
ablations, component-map reconstruction, physical calibration, deployment,
production APIs, configuration expansion and dashboard work. The legacy frontend
is retained as an archive and is not part of the runnable final demonstrator.
No further development stage is proposed.

## Preservation and release boundary

No existing result, dataset, partition, registry, framework, legacy source or
repository history is deleted or replaced. Curated copies of selected results
live under this directory so they can be included in a source release despite
the original ignored `artifacts/` location. A manifest records their source paths
and hashes. The original README working copy is retained byte-for-byte in
`evidence/root-readme-before-closure.md`, including the unrelated whitespace
change; the pre-existing untracked engineering review is left untouched.

Original raw prediction/budget artifacts remain local and are not all duplicated
into the concise release. The M2 inventory and curated full-precision summaries
document their provenance; source-level benchmark re-execution requires the
historical revisions and environment described in `docs/m2-reproduction.md`.
The final MATLAB run has no dependency on those ignored artifacts.

No push, remote tag, GitHub release publication, merge or pull request is
authorized by this closure. See [release notes](release-notes.md) and the generated
verification record for actual outcomes and the remaining publication action.

## Known limits

- Synthetic generator and inverse share the same governing equation; this tests
  conditional recovery, not model discrepancy or marine-engine validation.
- Known exact T1, pressure ratio and gamma; constant efficiency and one constant
  additive outlet bias; no inlet/pressure bias or correlated/multiple faults.
- No maps, flow inference, absolute compressor power, full plant reconstruction,
  sensor synchronization, field trials, calibrated uncertainty, reliability,
  remaining useful life or commercial readiness claim.
- Dataset units/stations and commercial-use licensing conflicts remain open as
  documented in the preserved provenance and source-resolution records.
- Numerical test tolerances and SVD cutoffs are arithmetic checks, not physical
  accuracy guarantees. Four identifiable cases and one rank failure establish no
  fault-detection rates, confidence coverage or robustness distribution.
