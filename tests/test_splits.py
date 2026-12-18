import json
from itertools import combinations
from pathlib import Path

import pytest

from naval_data import COLUMN_NAMES, PREDICTOR_NAMES, TARGET_NAMES, DatasetIntegrityError, load_dataset
from naval_data.schema import OFFICIAL_SHA256
from naval_data.splits import SplitError, generate_manifest, main, validate_manifest

DATASET = Path(__file__).resolve().parents[1] / "navalplantmaintenance.csv"
SEEDS = {"random-row": 316, "operating-point": None, "condition-pair": 316, "blocked-region": None}


@pytest.fixture(scope="module", params=SEEDS.keys())
def manifest(request):
    return generate_manifest(DATASET, request.param, seed=SEEDS[request.param])


@pytest.fixture(scope="module")
def coordinates():
    dataset = load_dataset(DATASET)
    return {
        row_id: (row[0], row[1], round(row[16] * 1000), round(row[17] * 1000))
        for row_id, row in enumerate(dataset.rows, 1)
    }


def test_serialisation_reproducibility_and_identity(manifest):
    decoded = json.loads(json.dumps(manifest))
    assert decoded == manifest
    assert decoded["dataset_sha256"] == OFFICIAL_SHA256
    assert decoded["dataset_row_count"] == 11_934
    validate_manifest(DATASET, decoded)


@pytest.mark.parametrize("protocol", ("random-row", "condition-pair"))
def test_seed_changes_membership_but_is_reproducible(protocol):
    first = generate_manifest(DATASET, protocol, seed=316)
    second = generate_manifest(DATASET, protocol, seed=317)
    assert first["folds"] != second["folds"]
    assert first == generate_manifest(DATASET, protocol, seed=316)


def test_partition_accounting(manifest):
    for fold in manifest["folds"]:
        partitions = fold["partitions"]
        assert list(partitions) == ["train", "validation", "test", "unused"]
        groups = []
        for partition in partitions.values():
            ids = partition["row_ids"]
            assert ids == sorted(set(ids))
            assert len(ids) == partition["row_count"]
            assert len(ids) == sum(point["row_count"] for point in partition["operating_points"])
            groups.append(set(ids))
        assert all(groups[:3])
        assert all(not left & right for left, right in combinations(groups, 2))
        assert set.union(*groups) == set(range(1, 11_935))


def test_random_counts():
    fold, = generate_manifest(DATASET, "random-row", seed=316)["folds"]
    assert [p["row_count"] for p in fold["partitions"].values()] == [8353, 1790, 1791, 0]


def test_operating_point_holdout(coordinates):
    folds = generate_manifest(DATASET, "operating-point")["folds"]
    speeds = list(range(3, 28, 3))
    assert len(folds) == len(speeds)
    for fold, speed, validation in zip(folds, speeds, [6, 9, 12, 15, 18, 21, 24, 21, 3]):
        parts = fold["partitions"]
        point_sets = [
            {coordinates[row_id][1] for row_id in parts[name]["row_ids"]}
            for name in ("train", "validation", "test")
        ]
        assert point_sets == [set(speeds) - {speed, validation}, {validation}, {speed}]
        assert [part["row_count"] for part in parts.values()] == [9282, 1326, 1326, 0]
        assert fold["configuration"]["regime"] == (
            "extrapolation" if speed in (3, 27) else "interpolation"
        )
        if speed not in (3, 27):
            assert min(point_sets[0]) < speed < max(point_sets[0])


def test_condition_pairs_never_cross_partitions(coordinates):
    folds = generate_manifest(DATASET, "condition-pair", seed=316)["folds"]
    all_test_pairs = set()
    assert len(folds) == 5
    for fold in folds:
        pair_sets = []
        for partition in ("train", "validation", "test"):
            ids = fold["partitions"][partition]["row_ids"]
            pairs = {coordinates[row_id][2:] for row_id in ids}
            assert len(ids) == 9 * len(pairs)
            pair_sets.append(pairs)
        assert all(not left & right for left, right in combinations(pair_sets, 2))
        assert not all_test_pairs & pair_sets[-1]
        all_test_pairs.update(pair_sets[-1])
    assert len(all_test_pairs) == 1326


@pytest.mark.parametrize("name, test_box, validation_box", [
    ("compressor-interior", (970, 979, 975, 1000), (985, 994, 975, 1000)),
    ("compressor-low", (950, 959, 975, 1000), (961, 970, 975, 1000)),
    ("turbine-interior", (950, 1000, 985, 989), (950, 1000, 992, 996)),
    ("turbine-low", (950, 1000, 975, 979), (950, 1000, 981, 985)),
    ("joint-interior", (970, 979, 985, 989), (985, 994, 992, 996)),
    ("joint-low", (950, 959, 975, 979), (961, 970, 981, 985)),
])
def test_blocked_boundary_and_buffer(coordinates, name, test_box, validation_box):
    fold = next(fold for fold in generate_manifest(DATASET, "blocked-region")["folds"]
                if fold["id"] == name)

    def rows_in(box, expansion=0):
        cmin, cmax, tmin, tmax = box
        return {row_id for row_id, (_, _, c, t) in coordinates.items()
                if cmin - expansion <= c <= cmax + expansion
                and tmin - expansion <= t <= tmax + expansion}

    test = rows_in(test_box)
    validation = rows_in(validation_box)
    expanded = rows_in(test_box, 1) | rows_in(validation_box, 1)
    assert not test & validation
    assert not rows_in(test_box, 1) & validation
    expected = {"test": test, "validation": validation, "train": coordinates.keys() - expanded,
                "unused": expanded - test - validation}
    for partition, ids in expected.items():
        assert set(fold["partitions"][partition]["row_ids"]) == ids


@pytest.mark.parametrize("protocol, seed", [
    ("unsupported", None), ("random-row", None), ("random-row", -1),
    ("condition-pair", True), ("condition-pair", 2**64),
    ("operating-point", 316), ("blocked-region", 316),
])
def test_invalid_protocol_configurations(protocol, seed):
    with pytest.raises(SplitError):
        generate_manifest(DATASET, protocol, seed=seed)


def test_dataset_mismatch(tmp_path):
    wrong_file = tmp_path / "modified.txt"
    wrong_file.write_bytes(DATASET.read_bytes() + b"\n")
    manifest = generate_manifest(DATASET, "operating-point")
    with pytest.raises(DatasetIntegrityError):
        validate_manifest(wrong_file, manifest)
    manifest["dataset_sha256"] = "0" * 64
    with pytest.raises(SplitError, match="SHA-256"):
        validate_manifest(DATASET, manifest)


@pytest.mark.parametrize("damage", ["empty", "overlap", "outside", "wrong_type", "wrong_count", "order"])
def test_malformed_partitions_are_rejected(damage):
    manifest = generate_manifest(DATASET, "random-row", seed=316)
    parts = manifest["folds"][0]["partitions"]
    validation = parts["validation"]
    if damage == "empty":
        validation["row_ids"].clear()
    elif damage == "overlap":
        validation["row_ids"][0] = parts["train"]["row_ids"][0]
    elif damage == "outside":
        validation["row_ids"][0] = 0
    elif damage == "wrong_type":
        validation["row_ids"][0] = float(validation["row_ids"][0])
    elif damage == "wrong_count":
        validation["row_count"] -= 1
    else:
        validation["row_ids"].reverse()
    with pytest.raises(SplitError, match="canonical"):
        validate_manifest(DATASET, manifest)


def test_canonical_predictors_exclude_targets():
    assert len(PREDICTOR_NAMES) == 16
    assert set(PREDICTOR_NAMES).isdisjoint(TARGET_NAMES)
    assert PREDICTOR_NAMES + TARGET_NAMES == COLUMN_NAMES


def test_cli_generates_validates_and_refuses_overwrite(tmp_path, monkeypatch, capsys):
    output = tmp_path / "splits.json"
    args = ["splits", "generate", str(DATASET), "random-row", str(output), "--seed", "316"]
    monkeypatch.setattr("sys.argv", args)
    main()
    original = output.read_bytes()
    with pytest.raises(SystemExit, match="1"):
        main()
    assert output.read_bytes() == original
    monkeypatch.setattr("sys.argv", ["splits", "validate", str(DATASET), str(output)])
    main()
    assert "Validated 1 fold(s)" in capsys.readouterr().out
