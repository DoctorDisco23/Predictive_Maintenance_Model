"""Synthetic-only representative timing. Full workload requires an operator decision."""
import argparse
import json
import platform
import time
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from .artifacts import publish
from .baselines import Baseline, GRIDS, PREPROCESS
from .engine import Transform


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Use 40 rows and B0 only")
    args = parser.parse_args()
    train_size, validation_size = (40, 10) if args.smoke else (10593, 2340)
    rng = np.random.default_rng(316)
    x = rng.normal(size=(train_size + validation_size, 16))
    y = rng.uniform(.95, 1, size=(train_size, 2))
    results = []
    with threadpool_limits(limits=1), TemporaryDirectory() as directory:
        for family, grid in GRIDS.items():
            if args.smoke and family != "B0":
                continue
            indices = sorted({0, len(grid) // 2, len(grid) - 1})
            for index in indices:
                estimator = Baseline(family, grid[index], 316)
                transform = Transform(PREPROCESS[family])
                start = time.perf_counter()
                transform.fit(x[:train_size].tolist())
                train = transform.apply(x[:train_size].tolist())
                pre = time.perf_counter() - start
                start = time.perf_counter()
                estimator.fit(train, y)
                fit = time.perf_counter() - start
                start = time.perf_counter()
                prediction = estimator.predict(transform.apply(x[train_size:].tolist()))
                predict = time.perf_counter() - start
                start = time.perf_counter()
                publish(Path(directory) / (family + str(index) + ".json"),
                        {"prediction": np.asarray(prediction).tolist()})
                artifact = time.perf_counter() - start
                results.append({"family": family, "parameters": grid[index], "train": train_size,
                                "validation": validation_size, "features": 16, "preprocessing_s": pre,
                                "fit_s": fit, "predict_s": predict, "artifact_s": artifact})
    estimates = {}
    for family in GRIDS:
        seconds = [sum(row[key] for key in ("preprocessing_s", "fit_s", "predict_s", "artifact_s"))
                   for row in results if row["family"] == family]
        if seconds:
            estimates[family] = max(seconds) * len(GRIDS[family]) * 21
    print(json.dumps({"synthetic": True, "python": platform.python_version(),
                      "numpy": np.__version__, "results": results,
                      "estimated_validation_seconds_by_family": estimates,
                      "estimated_validation_seconds": sum(estimates.values()),
                      "warning": "Observed synthetic timings are not a runtime guarantee."}, indent=2))


if __name__ == "__main__":
    main()
