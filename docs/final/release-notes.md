# Final release preparation - v1.0.0

**Physics-Informed Degradation and Sensor Fault Estimation for Marine Propulsion Systems: A Computational Engineering Study**

Final computational research demonstrator. This release concludes the project;
all speculative milestones are cancelled. No operational diagnostic, RUL,
commercial readiness or full thermodynamic fidelity is claimed.

## Included

- Base-MATLAB compressor efficiency and outlet-temperature sensor-bias estimator,
  five bounded synthetic cases, measurement/state reconstruction, baseline errors,
  rank-failure refusal and quantitative plots.
- Completed UCI statistical benchmark records, negative operating-point findings,
  curated full-precision summaries and representative original figures.
- Eight-page technical report with editable source and reproducible exporter,
  portfolio summary/architecture figure and interview preparation brief.
- Original Level 0/1A/1B MATLAB modules, dataset/protocol provenance and legacy
  implementations preserved as historical evidence.

## Run

From the repository root in MATLAB R2024a:

```matlab
addpath('matlab/final_demo');
run_demo('outputs/reproduction-01');
```

Use a new directory. Base MATLAB only. Expected files: `results.json`,
`metrics.csv`, `estimation.png`. The fifth case reports no unique estimate.
See `verification.json` for the executed final run, test outcomes and exceptions.

## Release controls

The source tree and evidence are prepared locally. `scripts/prepare_final_release.py`
creates an isolated archive and SHA-256 manifest of the explicit closure files
plus tracked source without staging or changing Git history. It excludes the
pre-existing untracked review and preserves all local files. The archive is not
proof of a clean commit; review `git status` before tagging.

The intended final source identifier is annotated local tag `v1.0.0`, created
at the reviewed closure commit. Confirm with `git show v1.0.0 --stat`; the final
handoff reports the actual commit/tag outcome. No external publication is
performed. Pushing the reviewed commit/tag and creating a GitHub release require
explicit user approval. Existing external-source licensing/provenance notices
apply; no new blanket license or commercial redistribution permission is asserted.

Raw M2 prediction/budget files remain in their original local ignored artifact
directories. The archive carries curated analysis evidence and its provenance,
not all historical raw predictions. The MATLAB demonstrator is self-contained
within the source archive; reproducing M2 from scratch is a separate historical
workflow and is not required for this release's smoke test.
