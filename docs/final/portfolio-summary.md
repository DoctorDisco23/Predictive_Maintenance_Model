# Physics-Informed Degradation and Sensor Fault Estimation for Marine Propulsion Systems: A Computational Engineering Study

**Undergraduate engineering research demonstrator | Python + MATLAB | Final study**

Investigated what static simulated propulsion data and a small physical model
can legitimately reveal about condition changes and sensor faults. Completed a
reproducible statistical benchmark, preserved its negative transfer findings, and
built a bounded compressor efficiency/bias estimation demonstration with explicit
identifiability failure.

![Separate statistical and physics investigations](figures/architecture.png)

The UCI branch used 11,934 simulated steady-state records, frozen splits, seven
baseline families and training-only preprocessing. Polynomial ridge achieved
compressor/turbine MAEs of 0.0000884552/0.0000972418 under random-row splits and
0.0000935771/0.0000988831 under condition-pair holdout. Transfer across unseen
operating points was poor: the training-mean baseline ranked first on pooled
normalized objective, and the maximum linear-model absolute error was 0.401424.
This failure is a central result, not omitted from the presentation.

![Original operating-point generalization comparison](figures/benchmark-operating-point.png)

The separate MATLAB branch reuses a conditional perfect-gas compressor equation.
A two-parameter linear least-squares inverse estimates constant efficiency loss
and one additive outlet-temperature bias across operating points, reconstructs
physical and measured temperature, and compares nominal, efficiency-only and
bias-only references. Five prescribed synthetic scenarios include rank failure.
Identifiable cases produced physical-temperature RMSE 0.094310 K and
measurement-reconstruction RMSE 0.158131 K under fixed +/-0.2 K perturbations.
Constant operating conditions correctly yield no unique parameter estimates.

![Synthetic recovery and rank-failure experiment](evidence/demo/estimation.png)

The work demonstrates experimental discipline, split-aware validation, physical
reasoning, inverse-problem formulation and honest failure reporting. Synthetic
recovery uses the same forward law as the inverse; no independent machinery,
dynamic degradation, calibrated fault probability, RUL, digital twin fidelity
or commercial readiness is claimed. The two investigations do not form a
validated integrated diagnostic pipeline.

Run the [MATLAB demonstration](../../matlab/final_demo/README.md), read the
[eight-page report](../../output/pdf/technical-report.pdf), or inspect the
[frozen benchmark results](../baseline-experimental-results.md). The original
frontend is retained as legacy material; it is not the final research interface.
