"""Generate and verify deterministic split manifests for the official UCI 316 payload."""

import argparse
import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from . import DatasetError, _coefficient_key, load_dataset
from .schema import OFFICIAL_OPERATING_POINTS, OPERATING_CONTEXT, TARGETS

PROTOCOL_VERSION = "1.0.0"
PROTOCOLS = ("random-row", "operating-point", "condition-pair", "blocked-region")
PARTITIONS = ("train", "validation", "test", "unused")
COMPRESSOR, TURBINE = TARGETS
COMPRESSOR_LIMITS = (COMPRESSOR.coefficient_levels.start, COMPRESSOR.coefficient_levels.stop - 1)
TURBINE_LIMITS = (TURBINE.coefficient_levels.start, TURBINE.coefficient_levels.stop - 1)

# Regions are inclusive integer-thousandth rectangles ordered as (kMc, kMt).
COMPRESSOR_INTERIOR = (970, 979)
COMPRESSOR_INTERIOR_VALIDATION = (985, 994)
COMPRESSOR_EDGE = (950, 959)
COMPRESSOR_EDGE_VALIDATION = (961, 970)
TURBINE_INTERIOR = (985, 989)
TURBINE_INTERIOR_VALIDATION = (992, 996)
TURBINE_EDGE = (975, 979)
TURBINE_EDGE_VALIDATION = (981, 985)
BLOCKS = (
    ("compressor-interior", "interpolation",
     (COMPRESSOR_INTERIOR, TURBINE_LIMITS), (COMPRESSOR_INTERIOR_VALIDATION, TURBINE_LIMITS)),
    ("compressor-low", "extrapolation",
     (COMPRESSOR_EDGE, TURBINE_LIMITS), (COMPRESSOR_EDGE_VALIDATION, TURBINE_LIMITS)),
    ("turbine-interior", "interpolation",
     (COMPRESSOR_LIMITS, TURBINE_INTERIOR), (COMPRESSOR_LIMITS, TURBINE_INTERIOR_VALIDATION)),
    ("turbine-low", "extrapolation",
     (COMPRESSOR_LIMITS, TURBINE_EDGE), (COMPRESSOR_LIMITS, TURBINE_EDGE_VALIDATION)),
    ("joint-interior", "interpolation",
     (COMPRESSOR_INTERIOR, TURBINE_INTERIOR),
     (COMPRESSOR_INTERIOR_VALIDATION, TURBINE_INTERIOR_VALIDATION)),
    ("joint-low", "corner-extrapolation",
     (COMPRESSOR_EDGE, TURBINE_EDGE), (COMPRESSOR_EDGE_VALIDATION, TURBINE_EDGE_VALIDATION)),
)
BUFFER_STEPS = 1


class SplitError(ValueError):
    """The protocol configuration or manifest is invalid."""


def _rank(seed, protocol, key):
    # Hash ranking avoids dependence on shuffle or pseudorandom generator versions.
    token = f"{PROTOCOL_VERSION}:{protocol}:{seed}:" + ",".join(map(str, key))
    return sha256(token.encode("ascii")).digest(), key


def _random_folds(rows, seed):
    ranked = sorted(rows, key=lambda row_id: _rank(seed, "random-row", (row_id,)))
    train_end = len(rows) * 70 // 100
    validation_end = train_end + len(rows) * 15 // 100
    yield "row", {"train_percent": 70, "validation_percent": 15, "test": "remainder"}, {
        "train": ranked[:train_end],
        "validation": ranked[train_end:validation_end],
        "test": ranked[validation_end:],
        "unused": [],
    }


def _operating_folds(rows):
    by_point = defaultdict(list)
    for row_id, (point, _) in rows.items():
        by_point[point].append(row_id)
    points = OFFICIAL_OPERATING_POINTS
    for index, test_point in enumerate(points):
        # Retain the 27 kn training anchor when 24 kn is the interior test.
        validation_index = index - 1 if index == len(points) - 2 else (index + 1) % len(points)
        validation_point = points[validation_index]
        train = [row_id for point in points if point not in (test_point, validation_point)
                 for row_id in by_point[point]]
        yield f"{test_point[1]}kn", {
            "test_point": list(test_point),
            "validation_point": list(validation_point),
            "regime": "extrapolation" if index in (0, len(points) - 1) else "interpolation",
        }, {
            "train": train,
            "validation": by_point[validation_point],
            "test": by_point[test_point],
            "unused": [],
        }


def _condition_folds(rows, seed):
    by_pair = defaultdict(list)
    for row_id, (_, pair) in rows.items():
        by_pair[pair].append(row_id)
    bucket_count = 5
    buckets = [[] for _ in range(bucket_count)]
    for index, pair in enumerate(sorted(by_pair, key=lambda pair: _rank(seed, "condition-pair", pair))):
        buckets[index % bucket_count].extend(by_pair[pair])
    for test_bucket in range(bucket_count):
        validation_bucket = (test_bucket + 1) % bucket_count
        train = [row_id for index, bucket in enumerate(buckets)
                 if index not in (test_bucket, validation_bucket) for row_id in bucket]
        yield f"bucket-{test_bucket}", {
            "bucket_count": bucket_count,
            "test_bucket": test_bucket,
            "validation_bucket": validation_bucket,
        }, {
            "train": train,
            "validation": buckets[validation_bucket],
            "test": buckets[test_bucket],
            "unused": [],
        }


def _in_region(pair, region, buffer=0):
    return all(low - buffer <= value <= high + buffer
               for value, (low, high) in zip(pair, region))


def _blocked_folds(rows):
    for name, regime, test, validation in BLOCKS:
        partitions = {partition: [] for partition in PARTITIONS}
        for row_id, (_, pair) in rows.items():
            if _in_region(pair, test):
                partition = "test"
            elif _in_region(pair, validation):
                partition = "validation"
            elif _in_region(pair, test, BUFFER_STEPS) or _in_region(pair, validation, BUFFER_STEPS):
                partition = "unused"
            else:
                partition = "train"
            partitions[partition].append(row_id)
        yield name, {
            "regime": regime,
            "test_bounds_thousandths": [list(bounds) for bounds in test],
            "validation_bounds_thousandths": [list(bounds) for bounds in validation],
            "buffer_steps": BUFFER_STEPS,
        }, partitions


def _coverage(ids, rows):
    points = Counter(rows[row_id][0] for row_id in ids)
    pairs = {rows[row_id][1] for row_id in ids}
    return {
        "row_count": len(ids),
        "operating_points": [
            {"lp": lp, "v": speed, "row_count": count}
            for (lp, speed), count in sorted(points.items())
        ],
        "coefficient_levels_thousandths": {
            variable.identifier: sorted({pair[index] for pair in pairs})
            for index, variable in enumerate(TARGETS)
        },
        "condition_pair_count": len(pairs),
    }


def _record_fold(name, config, partitions, rows):
    ids = [row_id for partition in PARTITIONS for row_id in partitions[partition]]
    if len(ids) != len(rows) or set(ids) != rows.keys():
        raise SplitError(f"Fold {name} must account for each row exactly once")
    if any(not partitions[partition] for partition in ("train", "validation", "test")):
        raise SplitError(f"Fold {name} contains an empty evaluation or training partition")
    return {
        "id": name,
        "configuration": config,
        "partitions": {
            partition: {"row_ids": sorted(partitions[partition]),
                        **_coverage(partitions[partition], rows)}
            for partition in PARTITIONS
        },
    }


def generate_manifest(path: str | Path, protocol: str, *, seed: int | None = None) -> dict:
    """Build all folds for one protocol against the byte-verified dataset."""
    if protocol not in PROTOCOLS:
        raise SplitError(f"Unknown protocol: {protocol!r}")
    seeded = protocol in ("random-row", "condition-pair")
    if seeded and (type(seed) is not int or not 0 <= seed < 2**64):
        raise SplitError(f"{protocol} requires an integer seed in [0, 2**64)")
    if not seeded and seed is not None:
        raise SplitError(f"{protocol} does not use a seed")

    dataset = load_dataset(path)
    rows = {
        row_id: (
            tuple(row[variable.index - 1] for variable in OPERATING_CONTEXT),
            tuple(_coefficient_key(row[variable.index - 1], variable, row_id) for variable in TARGETS),
        )
        for row_id, row in enumerate(dataset.rows, 1)
    }
    if protocol == "random-row":
        folds = _random_folds(rows, seed)
    elif protocol == "operating-point":
        folds = _operating_folds(rows)
    elif protocol == "condition-pair":
        folds = _condition_folds(rows, seed)
    else:
        folds = _blocked_folds(rows)
    return {
        "protocol_version": PROTOCOL_VERSION,
        "protocol": protocol,
        "seed": seed,
        "dataset_sha256": dataset.sha256,
        "dataset_row_count": len(rows),
        "row_id_definition": "one-based row number in the verified payload",
        "folds": [_record_fold(name, config, partitions, rows) for name, config, partitions in folds],
    }


def validate_manifest(path: str | Path, manifest: dict) -> None:
    """Verify dataset identity, configuration, exact membership and coverage."""
    if not isinstance(manifest, dict) or manifest.get("protocol_version") != PROTOCOL_VERSION:
        raise SplitError(f"Expected a manifest with protocol version {PROTOCOL_VERSION}")
    expected = generate_manifest(path, manifest.get("protocol"), seed=manifest.get("seed"))
    if manifest.get("dataset_sha256") != expected["dataset_sha256"]:
        raise SplitError("Manifest dataset SHA-256 does not match the official payload")
    # Compare JSON representations so, for example, booleans cannot stand in for row IDs.
    if json.dumps(manifest, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise SplitError("Manifest differs from the canonical partitions or coverage")


def _unique_keys(items):
    result = {}
    for key, value in items:
        if key in result:
            raise SplitError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    generate = commands.add_parser("generate", help="Generate a new JSON manifest")
    generate.add_argument("dataset", type=Path)
    generate.add_argument("protocol", choices=PROTOCOLS)
    generate.add_argument("manifest", type=Path)
    generate.add_argument("--seed", type=int)
    validate = commands.add_parser("validate", help="Verify a JSON manifest against the dataset")
    validate.add_argument("dataset", type=Path)
    validate.add_argument("manifest", type=Path)
    args = parser.parse_args()

    try:
        if args.command == "generate":
            manifest = generate_manifest(args.dataset, args.protocol, seed=args.seed)
            with args.manifest.open("x", encoding="utf-8", newline="\n") as output:
                json.dump(manifest, output, indent=2)
                output.write("\n")
        else:
            with args.manifest.open(encoding="utf-8") as source:
                manifest = json.load(source, object_pairs_hook=_unique_keys)
            validate_manifest(args.dataset, manifest)
            print(f"Validated {len(manifest['folds'])} fold(s): {args.manifest}")
    except (DatasetError, OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
