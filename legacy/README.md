# Legacy prototypes

`python/` preserves all eight root Python files. `dataset.py` and `layer2.py` are empty placeholders. The mapper, semantic demo and integration script remain together with the estimator so sibling imports resolve when invoked by script path.

`clean_my_data.py`, `engine_demo.py`, `naval_brain.py` and `pipeline_test.py` resolve `navalplantmaintenance.csv` relative to the process working directory. For any separately authorised run, use the repository root as the working directory and invoke the script by its `legacy/python/` path. The cleaner writes `NAVY_DATA_CLEAN.csv` in that working directory. Update references to the old root-level script paths. No legacy code was run during M1.3.

`dashboard/naval-predictive-maintenance.zip` preserves the existing React/Vite demonstration as an intact archive. Internal project paths are unchanged. The browser app generates sample values locally with a timer and random noise. Its displays are demonstration outputs.
