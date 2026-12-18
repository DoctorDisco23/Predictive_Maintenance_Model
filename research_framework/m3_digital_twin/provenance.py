"""
Parameter provenance definitions.

Provenance semantics:

- assumed:
    Provisional value. Must never be represented as physically validated.

- sourced:
    Value taken from an external source. Requires source metadata.

- calibrated:
    Value adjusted to match reference behaviour. Requires calibration note/source.

- experimentally_fitted:
    Value fitted from experimental data. Requires source/notes.

This module contains no physics.
"""

from enum import Enum

from .errors import InvalidProvenanceError


class Provenance(str, Enum):
    SOURCED = "sourced"
    ASSUMED = "assumed"
    CALIBRATED = "calibrated"
    EXPERIMENTALLY_FITTED = "experimentally_fitted"


_ALLOWED_RAW_VALUES = {item.value for item in Provenance}

_VALIDATED_PROVENANCE = {
    Provenance.SOURCED,
    Provenance.CALIBRATED,
    Provenance.EXPERIMENTALLY_FITTED,
}


def normalize_provenance(value: object) -> Provenance:
    """
    Normalize a provenance value to the Provenance enum.

    Raises:
        InvalidProvenanceError:
            If the provenance value is not one of the allowed labels.
    """
    if isinstance(value, Provenance):
        return value

    if isinstance(value, str):
        normalized = value.strip().lower()
        try:
            return Provenance(normalized)
        except ValueError as exc:
            raise InvalidProvenanceError(
                f"Invalid provenance '{value}'. "
                f"Allowed values are: {sorted(_ALLOWED_RAW_VALUES)}."
            ) from exc

    raise InvalidProvenanceError(
        f"Provenance must be a string or Provenance enum, got {type(value).__name__}."
    )


def is_validated(provenance: Provenance) -> bool:
    """
    Return True only if the provenance category may represent a validated value.

    assumed is never validated.
    """
    return provenance in _VALIDATED_PROVENANCE
