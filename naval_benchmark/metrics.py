"""Descriptive metrics in coefficient units; all inputs must be finite."""
from math import fsum, isfinite, sqrt
from decimal import Decimal

from naval_data import TARGET_NAMES
from naval_data.schema import TARGETS


def paired(row):
    if len(row) != 2 or not all(isfinite(x) for x in row):
        raise ValueError("Expected two finite coefficients in canonical order")
    return tuple(map(float, row))


def metrics(records):
    n = len(records)
    result = {"n": n, "targets": {}}
    successes = 0
    for record in records:
        actual = paired(record["actual"])
        prediction = paired(record["prediction"])
        successes += all(abs(Decimal(str(a)) - Decimal(str(b))) <= Decimal("0.001")
                         for a, b in zip(actual, prediction))
    result["joint_success"] = successes / n if n else None
    for j, variable in enumerate(TARGETS):
        low = variable.coefficient_levels.start / 1000
        high = (variable.coefficient_levels.stop - 1) / 1000
        actual = [r["actual"][j] for r in records]
        predicted = [r["prediction"][j] for r in records]
        errors = [p - a for p, a in zip(predicted, actual)]
        mae = fsum(map(abs, errors)) / n if n else None
        peak = max(map(abs, errors), default=None)
        mean = fsum(actual) / n if n else None
        variance = fsum((a - mean)**2 for a in actual) if len(set(actual)) > 1 else 0
        squared = fsum(e*e for e in errors)
        result["targets"][variable.identifier] = {
            "mae": mae, "rmse": sqrt(squared/n) if n else None, "max_abs": peak,
            "bias": fsum(errors)/n if n else None, "r2": 1 - squared/variance if variance else None,
            "r2_reason": None if variance else ("constant target" if n else "empty"),
            "normalised_mae": mae / ((variable.coefficient_levels.stop-1-variable.coefficient_levels.start)/1000) if n else None,
            "mean_steps": mae/0.001 if n else None, "max_steps": peak/0.001 if n else None,
            "out_of_range": sum(p < low or p > high for p in predicted),
        }
    return result


def summarise(groups):
    """Macro and worst values across named regime or fold metric dictionaries."""
    result = {}
    for name in TARGET_NAMES:
        for metric in ("mae", "rmse", "max_abs", "bias", "r2", "normalised_mae", "mean_steps", "max_steps", "joint_success"):
            values = {}
            for group, report in groups.items():
                value = report[metric] if metric == "joint_success" else report["targets"][name][metric]
                if value is not None:
                    values[group] = value
            def severity(key):
                v = values[key]
                if metric in ("r2", "joint_success"):
                    return -v
                return abs(v) if metric == "bias" else v
            worst = max(values, key=severity) if values else None
            result[f"{name}/{metric}"] = {"groups": len(values), "worst_group": worst,
                "worst": values.get(worst), "macro": fsum(values.values())/len(values) if values else None}
    return result
