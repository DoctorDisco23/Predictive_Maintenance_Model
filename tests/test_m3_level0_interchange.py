"""Test the small transport boundary, without running predictive experiments."""
import copy
import json
import math
from pathlib import Path

import pytest

from scripts.m3_level0_interchange import (
    FIELDS, FIXTURE, HAND_REFERENCE, SHA256, prepare, verify, write_new,
)

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = ROOT / "matlab/m3_level0/scenarios-v1.json"


def test_only_seven_predictors_cross_boundary(tmp_path):
    output = tmp_path / "input.json"
    prepare(ROOT / "navalplantmaintenance.csv", output)
    data = json.loads(output.read_text())
    assert data["dataset_sha256"] == SHA256
    assert data["row_ids"] == list(range(1, 11935))
    assert set(data["raw"]) == set(FIELDS)
    assert not {"kMc", "kMt", "Ts", "Tp", "v", "lp"}.intersection(data["raw"])
    assert data["fixture"] == FIXTURE
    assert all(len(column) == 11934 for column in data["raw"].values())
    with pytest.raises(FileExistsError):
        prepare(ROOT / "navalplantmaintenance.csv", output)


def test_wrong_payload_and_nonfinite_json_rejected(tmp_path):
    dataset = tmp_path / "other.txt"
    dataset.write_text("0 1\n")
    with pytest.raises(ValueError, match="bytes"):
        prepare(dataset, tmp_path / "input.json")
    with pytest.raises(ValueError):
        write_new(tmp_path / "nan.json", {"value": math.nan})


def test_contract_covers_original_order_and_exclusions():
    contract = json.loads((ROOT / "matlab/m3_level0/measurement-contract-v1.json").read_text())
    variables = contract["variables"]
    assert [v["index"] for v in variables] == list(range(1, 19))
    assert [v["id"] for v in variables] == "lp v GTT GTn GGn Ts Tp T48 T1 T2 P48 P1 P2 Pexh TIC mf kMc kMt".split()
    assert contract["dataset_sha256"] == SHA256
    assert {v["id"] for v in variables if v["level0_input"]} == set(FIELDS)
    assert all(v["conversion_eligibility"] == "excluded_ambiguous" for v in variables if v["id"] in {"Ts", "Tp"})
    scenarios = json.loads(SCENARIOS.read_text())["scenarios"]
    assert len(scenarios) == 12
    assert len({s["id"] for s in scenarios}) == 12
    assert {s["temperature"] for s in scenarios} == {"raw_K", "published_C"}
    assert {s["torque"] for s in scenarios} == {"raw_Nm", "published_kNm"}
    assert all(s["evidence"] == "P_conditional_not_validated" for s in scenarios)


def returned_files(directory):
    """A minimal schema fixture, not calculated full-grid evidence."""
    definitions = json.loads(SCENARIOS.read_text())
    summaries = []
    for scenario in definitions["scenarios"]:
        stats = {}
        for key in HAND_REFERENCE:
            excluded = scenario["state"] == "static_unconverted" and key in {"pi_c", "T2s_K", "eta_c_apparent", "w_c_J_kg"}
            stats[key] = {"finite_count": 0 if excluded else 11934,
                          "invalid_count": 11934 if excluded else 0,
                          "minimum": None if excluded else 1,
                          "maximum": None if excluded else 1,
                          "mean": None if excluded else 1,
                          "reason_counts": {"excluded" if excluded else "ok": 11934}}
        summaries.append({"scenario": scenario, "statistics": stats})
    summary = {"version": "1.0.0", "row_count": 11934, "dataset_sha256": SHA256, "scenarios": summaries}
    fixture = {"row_count": 1, "scenario": definitions["scenarios"][0], "value": HAND_REFERENCE,
               "reason": {key: "ok" for key in HAND_REFERENCE},
               "units": {"pi_c": "1", "T2s_K": "K", "w_c_J_kg": "J/kg", "shaft_power_W": "W", "fuel_energy_W": "W"}}
    for name, data in (("summary.json", summary), ("interchange-result.json", fixture)):
        (directory / name).write_text(json.dumps(data))
    return summary, fixture


def test_return_boundary_detects_value_unit_scenario_and_null_corruption(tmp_path):
    summary, fixture = returned_files(tmp_path)
    assert verify(tmp_path, SCENARIOS)["status"] == "passed"
    for mutation in ("value", "unit", "scenario"):
        changed = copy.deepcopy(fixture)
        if mutation == "value":
            changed["value"]["T2s_K"] = 1199
        elif mutation == "unit":
            changed["units"]["shaft_power_W"] = "kW"
        else:
            changed["scenario"]["evidence"] = "verified"
        (tmp_path / "interchange-result.json").write_text(json.dumps(changed))
        with pytest.raises(ValueError):
            verify(tmp_path, SCENARIOS)
    (tmp_path / "interchange-result.json").write_text(json.dumps(fixture))
    summary["scenarios"][-1]["statistics"]["pi_c"]["minimum"] = 1
    (tmp_path / "summary.json").write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="Static"):
        verify(tmp_path, SCENARIOS)
