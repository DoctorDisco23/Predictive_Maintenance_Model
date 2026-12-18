from hashlib import sha256
from pathlib import Path

import pytest

from naval_data import (
    COLUMN_NAMES,
    PREDICTOR_NAMES,
    TARGET_NAMES,
    DatasetError,
    DatasetFormatError,
    DatasetIntegrityError,
    load_dataset,
    profile_dataset,
)
from naval_data.schema import OFFICIAL_SHA256, OPERATING_CONTEXT, SCHEMA, TARGETS


ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["1.138", "3"] + ["2"] * 14 + ["0.950", "0.975"]


@pytest.fixture
def fixture_file(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text(" \t".join(FIELDS) + "\n", encoding="ascii")
    return path


def test_schema_defines_order_roles_and_aliases():
    assert tuple(variable.index for variable in SCHEMA) == tuple(range(1, 19))
    assert COLUMN_NAMES == (
        "lp", "v", "GTT", "GTn", "GGn", "Ts", "Tp", "T48", "T1", "T2", "P48",
        "P1", "P2", "Pexh", "TIC", "mf", "kMc", "kMt",
    )
    assert PREDICTOR_NAMES == COLUMN_NAMES[:16]
    assert TARGET_NAMES == ("kMc", "kMt")
    assert tuple(variable.identifier for variable in OPERATING_CONTEXT) == ("lp", "v")
    assert tuple(variable.coefficient_levels for variable in TARGETS) == (
        range(950, 1001), range(975, 1001),
    )
    aliases = [alias for variable in SCHEMA for alias in variable.legacy_aliases]
    assert len(aliases) == len(set(aliases))
    assert SCHEMA[5].published_unit == "kN"
    assert SCHEMA[5].unit_status == "ambiguous"


def test_loader_separates_targets_and_preserves_source(fixture_file):
    source = fixture_file.read_bytes()
    result = load_dataset(fixture_file, verify_integrity=False)
    assert result.rows == (tuple(map(float, FIELDS)),)
    assert result.predictors == (tuple(map(float, FIELDS[:16])),)
    assert result.targets == ((0.950, 0.975),)
    assert result.sha256 == sha256(source).hexdigest()
    assert fixture_file.read_bytes() == source


def test_integrity_check_is_on_by_default(fixture_file):
    with pytest.raises(DatasetIntegrityError, match="SHA-256 mismatch"):
        load_dataset(fixture_file)


def test_missing_file(tmp_path):
    with pytest.raises(DatasetError, match="Cannot read"):
        load_dataset(tmp_path / "absent.txt")


@pytest.mark.parametrize("payload, message", [
    (b"", "no data rows"),
    (b"\n", "Line 1: expected 18 fields, found 0"),
    (b"\xff", "expected ASCII"),
    (b" ".join([b"1"] * 17), "expected 18 fields, found 17"),
    (b" ".join([b"1"] * 19), "expected 18 fields, found 19"),
])
def test_invalid_file_structure(fixture_file, payload, message):
    fixture_file.write_bytes(payload)
    with pytest.raises(DatasetFormatError, match=message):
        load_dataset(fixture_file, verify_integrity=False)


@pytest.mark.parametrize("token, message", [
    ("missing", "invalid numeric field"),
    ("NaN", "non-finite value"),
    ("-inf", "non-finite value"),
    ("1e999", "non-finite value"),
])
def test_bad_value_reports_row_and_column(fixture_file, token, message):
    row = FIELDS.copy()
    row[2] = token
    fixture_file.write_text(" ".join(FIELDS) + "\n" + " ".join(row), encoding="ascii")
    with pytest.raises(DatasetFormatError, match=f"Line 2, GTT: {message}"):
        load_dataset(fixture_file, verify_integrity=False)


@pytest.mark.parametrize("index, token, message", [
    (16, "0.95049", "kMc: .*off the official"),
    (16, "-1e308", "kMc: .*outside the official"),
    (17, "0.974", "kMt: .*outside the official"),
    (17, "1.001", "kMt: .*outside the official"),
])
def test_profiler_rejects_invalid_coefficient_before_grouping(fixture_file, index, token, message):
    row = FIELDS.copy()
    row[index] = token
    fixture_file.write_text(" ".join(row), encoding="ascii")
    dataset = load_dataset(fixture_file, verify_integrity=False)
    with pytest.raises(DatasetFormatError, match=message):
        profile_dataset(dataset)


def test_profile_detects_duplicate_rows_repeated_cells_and_unexpected_context(fixture_file):
    changed_reading = FIELDS.copy()
    changed_reading[2] = "5"
    changed_context = FIELDS.copy()
    changed_context[0] = "2"
    rows = [FIELDS, FIELDS, changed_reading, changed_context]
    fixture_file.write_text("\n".join(" ".join(row) for row in rows), encoding="ascii")
    report = profile_dataset(load_dataset(fixture_file, verify_integrity=False))
    assert report["duplicate_rows"] == 1
    assert report["repeated_grid_cells"] == 2
    assert report["missing_grid_cells"] == 11_933
    assert report["unexpected_grid_cells"] == 1
    assert not report["operating_context_one_to_one"]
    assert not report["official_grid_complete"]
    assert report["coefficient_levels_thousandths"] == {"kMc": [950], "kMt": [975]}


def test_official_dataset_integration():
    path = ROOT / "navalplantmaintenance.csv"
    dataset = load_dataset(path)
    report = profile_dataset(dataset)
    assert report["sha256"] == OFFICIAL_SHA256
    assert (report["rows"], report["columns"]) == (11_934, 18)
    assert report["missing_values"] == report["non_finite_values"] == 0
    assert report["duplicate_rows"] == 0
    assert report["constant_columns"] == {"T1": 288, "P1": 0.998}
    assert report["identical_columns"] == [("Ts", "Tp")]
    assert report["operating_context_one_to_one"]
    assert [point["v"] for point in report["operating_points"]] == list(range(3, 28, 3))
    assert {point["rows"] for point in report["operating_points"]} == {1326}
    assert report["coefficient_levels_thousandths"] == {
        "kMc": list(range(950, 1001)), "kMt": list(range(975, 1001)),
    }
    assert report["coefficient_ranges"] == {"kMc": (0.950, 1.0), "kMt": (0.975, 1.0)}
    assert report["unique_coefficient_pairs"] == 1326
    assert report["official_grid_complete"]
    assert sha256(path.read_bytes()).hexdigest() == OFFICIAL_SHA256
