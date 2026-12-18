"""Load and profile the UCI 316 dataset with the Python standard library."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
from math import isfinite
from pathlib import Path

from .schema import (
    OFFICIAL_OPERATING_POINTS,
    OFFICIAL_SHA256,
    OPERATING_CONTEXT,
    PREDICTORS,
    SCHEMA,
    TARGETS,
    Variable,
)

Row = tuple[float, ...]
COLUMN_NAMES = tuple(variable.identifier for variable in SCHEMA)
PREDICTOR_NAMES = tuple(variable.identifier for variable in PREDICTORS)
TARGET_NAMES = tuple(variable.identifier for variable in TARGETS)


class DatasetError(ValueError):
    """A dataset cannot be read or validated."""


class DatasetIntegrityError(DatasetError):
    """The dataset bytes differ from the official payload."""


class DatasetFormatError(DatasetError):
    """The dataset contains missing or invalid fields."""


@dataclass(frozen=True)
class Dataset:
    """Validated records in canonical file order."""

    rows: tuple[Row, ...]
    sha256: str

    @property
    def predictors(self) -> tuple[Row, ...]:
        return tuple(
            tuple(row[variable.index - 1] for variable in PREDICTORS) for row in self.rows
        )

    @property
    def targets(self) -> tuple[Row, ...]:
        return tuple(
            tuple(row[variable.index - 1] for variable in TARGETS) for row in self.rows
        )


def _parse_row(line: str, number: int) -> Row:
    fields = line.split()
    if len(fields) != len(SCHEMA):
        raise DatasetFormatError(
            f"Line {number}: expected {len(SCHEMA)} fields, found {len(fields)}"
        )

    values = []
    for variable, field in zip(SCHEMA, fields):
        try:
            value = float(field)
        except ValueError as exc:
            raise DatasetFormatError(
                f"Line {number}, {variable.identifier}: invalid numeric field {field!r}"
            ) from exc
        if not isfinite(value):
            raise DatasetFormatError(
                f"Line {number}, {variable.identifier}: non-finite value {field!r}"
            )
        values.append(value)
    return tuple(values)


def load_dataset(path: str | Path, *, verify_integrity: bool = True) -> Dataset:
    """Read an explicit path. Disable hash enforcement for deliberate fixtures."""
    source = Path(path)
    try:
        raw = source.read_bytes()
    except OSError as exc:
        raise DatasetError(f"Cannot read {source}: {exc}") from exc

    digest = sha256(raw).hexdigest()
    if verify_integrity and digest != OFFICIAL_SHA256:
        raise DatasetIntegrityError(
            f"SHA-256 mismatch for {source}: expected {OFFICIAL_SHA256}, got {digest}"
        )
    try:
        lines = raw.decode("ascii").splitlines()
    except UnicodeDecodeError as exc:
        raise DatasetFormatError(f"{source}: expected ASCII text") from exc
    if not lines:
        raise DatasetFormatError(f"{source}: no data rows")

    return Dataset(
        rows=tuple(_parse_row(line, number) for number, line in enumerate(lines, 1)),
        sha256=digest,
    )


def _coefficient_key(value: float, variable: Variable, row_number: int) -> int:
    levels = variable.coefficient_levels
    assert levels is not None
    if not levels.start / 1000 <= value <= (levels.stop - 1) / 1000:
        raise DatasetFormatError(
            f"Row {row_number}, {variable.identifier}: {value} is outside the official range"
        )
    key = round(value * 1000)
    if key not in levels or value != key / 1000:
        raise DatasetFormatError(
            f"Row {row_number}, {variable.identifier}: {value} is off the official 0.001 grid"
        )
    return key


def profile_dataset(dataset: Dataset) -> dict:
    """Summarise validated rows and compare their coordinates with the official grid."""
    rows = dataset.rows
    series = dict(zip(COLUMN_NAMES, zip(*rows)))
    context = tuple(zip(*(series[variable.identifier] for variable in OPERATING_CONTEXT)))
    groups = Counter(context)
    pairs = tuple(
        tuple(_coefficient_key(row[variable.index - 1], variable, number) for variable in TARGETS)
        for number, row in enumerate(rows, 1)
    )
    cells = set(zip(context, pairs))
    expected_pairs = product(*(variable.coefficient_levels for variable in TARGETS))
    expected_cells = set(product(OFFICIAL_OPERATING_POINTS, expected_pairs))
    missing_cells = len(expected_cells - cells)
    unexpected_cells = len(cells - expected_cells)
    repeated_cells = len(rows) - len(cells)
    return {
        "sha256": dataset.sha256,
        "rows": len(rows),
        "columns": len(COLUMN_NAMES),
        "missing_values": 0,  # The loader rejects incomplete rows.
        "non_finite_values": 0,  # The loader rejects non-finite fields.
        "duplicate_rows": len(rows) - len(set(rows)),
        "constant_columns": {
            name: values[0] for name, values in series.items() if len(set(values)) == 1
        },
        "identical_columns": [
            (first, second) for first, second in combinations(COLUMN_NAMES, 2)
            if series[first] == series[second]
        ],
        "operating_context_one_to_one": (
            len(groups) == len(set(series["lp"])) == len(set(series["v"]))
        ),
        "operating_points": [
            {"lp": lp, "v": speed, "rows": count}
            for (lp, speed), count in sorted(groups.items())
        ],
        "coefficient_levels_thousandths": {
            name: sorted(set(levels)) for name, levels in zip(TARGET_NAMES, zip(*pairs))
        },
        "coefficient_ranges": {
            name: (min(series[name]), max(series[name])) for name in TARGET_NAMES
        },
        "unique_coefficient_pairs": len(set(pairs)),
        "expected_grid_cells": len(expected_cells),
        "missing_grid_cells": missing_cells,
        "unexpected_grid_cells": unexpected_cells,
        "repeated_grid_cells": repeated_cells,
        "official_grid_complete": not (missing_cells or unexpected_cells or repeated_cells),
    }
