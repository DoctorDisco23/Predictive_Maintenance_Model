"""
Unit schema validation.

This module performs schema-level unit validation only.

It does NOT implement a full dimensional-analysis engine.

Composite units are accepted as exact declared strings from the locked M3.1
parameter configuration.
"""

from .errors import UnitConsistencyError


KNOWN_UNITS = frozenset(
    {
        # Non-dimensional / configuration labels
        "category",
        "mixed",
        "dimensionless",

        # Time / frequency
        "s",
        "Hz",

        # Angular motion
        "rad",
        "rad/s",
        "rev",
        "rev/s",
        "rev/s^2",

        # Pitch / angle
        "deg",
        "deg/s",

        # Linear motion
        "m",
        "m/s",
        "m/s^2",

        # Mass / density / flow
        "kg",
        "kg/s",
        "kg/m^3",
        "kg*m^2",

        # Force / torque / resistance
        "N",
        "N*m",
        "N*m*s/rad",
        "N*s/m",
        "N*s^2/m^2",

        # Energy / temperature
        "J/kg",
        "K",
        "K/(rad/s)",

        # Control gain units used in M3.1
        "dimensionless/(rev/s)",
        "dimensionless/rev",
        "dimensionless*s/rev",
        "1/rad",
        "1/(rad*s)",
    }
)


def normalize_unit(unit: object) -> str:
    """
    Normalize a unit string.

    Raises:
        UnitConsistencyError:
            If the unit is not a non-empty string.
    """
    if not isinstance(unit, str):
        raise UnitConsistencyError(
            f"Unit must be a string, got {type(unit).__name__}."
        )

    normalized = unit.strip()

    if not normalized:
        raise UnitConsistencyError("Unit must not be empty.")

    return normalized


def validate_unit(unit: object) -> str:
    """
    Validate that a unit is known in the M3.2 schema.

    Returns:
        The normalized unit string.

    Raises:
        UnitConsistencyError:
            If the unit is unknown.
    """
    normalized = normalize_unit(unit)

    if normalized not in KNOWN_UNITS:
        raise UnitConsistencyError(
            f"Unknown unit '{unit}'. "
            "M3.2 uses explicit unit-string validation only. "
            "Add the unit to units.py only if it is part of an approved schema change."
        )

    return normalized


def check_unit(expected: object, actual: object) -> str:
    """
    Check that two units are known and identical.

    Returns:
        The normalized actual unit.

    Raises:
        UnitConsistencyError:
            If either unit is invalid or the units differ.
    """
    expected_normalized = validate_unit(expected)
    actual_normalized = validate_unit(actual)

    if expected_normalized != actual_normalized:
        raise UnitConsistencyError(
            f"Unit mismatch: expected '{expected_normalized}', got '{actual_normalized}'."
        )

    return actual_normalized
