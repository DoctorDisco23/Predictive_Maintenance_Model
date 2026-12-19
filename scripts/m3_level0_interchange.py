"""Minimal JSON interchange/integrity checks; MATLAB owns physical calculations.

No estimator, calibration, target-dependent selection or M2 artifact writes.
The verifier uses a fixed hand-calculated synthetic fixture, not a second
full-grid Python implementation of the MATLAB calculator.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

SHA256 = "de0ea69da1efaab8b9655ffed828547d10dd68c1fb8c6e0163e6a988def393a6"
FIELDS = {"T1": 8, "T2": 9, "P1": 11, "P2": 12, "GTT": 2, "GTn": 3, "mf": 15}
# pi=128, gamma=7/5 -> isentropic temperature ratio exactly 4.
# T1=300 K, T2=1425 K: eta=(1200-300)/(1425-300)=4/5.
FIXTURE = {"T1": [300.0], "T2": [1425.0], "P1": [1.0], "P2": [128.0],
           "GTT": [1000.0], "GTn": [60.0], "mf": [0.1]}
HAND_REFERENCE = {"pi_c": 128.0, "delta_T_K": 1125.0, "T2s_K": 1200.0,
                  "eta_c_apparent": 0.8, "w_c_J_kg": 1130625.0,
                  "omega_rad_s": 2 * math.pi, "shaft_power_W": 2000 * math.pi,
                  "fuel_energy_W": 4300000.0,
                  "eta_fuel_shaft_apparent": 2000 * math.pi / 4300000.0}


def write_new(path: Path, data: dict) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")


def prepare(dataset: Path, output: Path) -> None:
    payload = dataset.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != SHA256:
        raise ValueError("Dataset bytes differ from the preserved release")
    rows = [list(map(float, line.split())) for line in payload.splitlines()]
    if len(rows) != 11934 or any(len(row) != 18 or not all(map(math.isfinite, row)) for row in rows):
        raise ValueError("Unexpected grid dimensions or nonfinite data")
    raw = {key: [row[index] for row in rows] for key, index in FIELDS.items()}
    # No kMc/kMt, row-derived group labels, operating-point labels or other
    # channels cross the calculation boundary. IDs preserve file order only.
    write_new(output, {"version": "1.0.0", "dataset_sha256": digest,
                       "row_ids": list(range(1, 11935)), "raw": raw, "fixture": FIXTURE})


def scalar(value):
    return value[0] if isinstance(value, list) and len(value) == 1 else value


def verify(directory: Path, scenarios_path: Path) -> dict:
    summary = json.loads((directory / "summary.json").read_text(encoding="utf-8"))
    fixture = json.loads((directory / "interchange-result.json").read_text(encoding="utf-8"))
    definitions = json.loads(scenarios_path.read_text(encoding="utf-8"))
    if summary["version"] != "1.0.0" or summary["dataset_sha256"] != SHA256 or summary["row_count"] != 11934:
        raise ValueError("Incorrect summary identity")
    if [item["scenario"] for item in summary["scenarios"]] != definitions["scenarios"]:
        raise ValueError("Scenario identities/order changed across interchange")
    if fixture["scenario"] != definitions["scenarios"][0] or fixture["row_count"] != 1:
        raise ValueError("Hand fixture has wrong scenario or row count")
    expected_s = definitions["scenarios"][0]
    if not (expected_s["temperature"] == "raw_K" and expected_s["torque"] == "raw_Nm"
            and expected_s["pressure"] == "absolute_bar" and expected_s["state"] == "total_assumed"
            and expected_s["gamma_air"] == 1.4 and expected_s["cp_air_J_kgK"] == 1005
            and expected_s["LHV_J_kg"] == 43e6):
        raise ValueError("Hand-reference assumptions no longer match")
    for key, expected in HAND_REFERENCE.items():
        actual = scalar(fixture["value"][key])
        if not isinstance(actual, (int, float)) or not math.isfinite(actual) or not math.isclose(actual, expected, rel_tol=2e-12, abs_tol=1e-10):
            raise ValueError(f"Hand-reference mismatch: {key}: {actual} != {expected}")
        if scalar(fixture["reason"][key]) != "ok":
            raise ValueError(f"Unexpected fixture invalid-domain reason: {key}")
    expected_units = {"pi_c": "1", "T2s_K": "K", "w_c_J_kg": "J/kg",
                      "shaft_power_W": "W", "fuel_energy_W": "W"}
    for key, unit in expected_units.items():
        if fixture["units"][key] != unit:
            raise ValueError(f"Interchange unit mismatch: {key}")
    for scenario in summary["scenarios"]:
        for key, stat in scenario["statistics"].items():
            if stat["finite_count"] + stat["invalid_count"] != 11934 or sum(stat["reason_counts"].values()) != 11934:
                raise ValueError(f"Counts do not cover grid: {key}")
            for field in ("minimum", "maximum", "mean"):
                value = stat[field]
                if value is not None and not math.isfinite(value):
                    raise ValueError("Nonfinite JSON value escaped null encoding")
        if scenario["scenario"]["state"] == "static_unconverted":
            for key in ("pi_c", "T2s_K", "eta_c_apparent", "w_c_J_kg"):
                stat = scenario["statistics"][key]
                if stat["finite_count"] != 0 or stat["minimum"] is not None:
                    raise ValueError("Static states incorrectly admitted to total-state equations")
    return {"status": "passed", "fixture_quantities_checked": len(HAND_REFERENCE),
            "scenario_count": len(summary["scenarios"]), "row_count": 11934,
            "meaning": "mathematical/interchange verification only; no independent plant validation"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    command = sub.add_parser("prepare")
    command.add_argument("dataset", type=Path)
    command.add_argument("output", type=Path)
    command = sub.add_parser("verify")
    command.add_argument("directory", type=Path)
    command.add_argument("scenarios", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.dataset, args.output)
        print("Prepared hash-bound seven-predictor MATLAB input; no target export")
    else:
        print(json.dumps(verify(args.directory, args.scenarios), indent=2))


if __name__ == "__main__":
    main()
