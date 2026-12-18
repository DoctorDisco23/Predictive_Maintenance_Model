"""
M3.2 parameter loading and validation.

This module implements:

- parameter schema validation,
- provenance validation,
- unit schema validation,
- numeric bounds validation,
- YAML loading for configs/m3/parameters.yaml.

It intentionally does NOT implement:
- ODEs,
- controller laws,
- physical subsystem equations,
- sensor/network models,
- degradation/fault logic,
- ML/NLP/fusion logic,
- RUL/prognostic logic.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator, Mapping, Optional, Union

import yaml

from .errors import (
    InvalidProvenanceError,
    ParameterBoundsError,
    ParameterMissingError,
    ParameterSchemaError,
    ParameterTypeError,
)
from .provenance import Provenance, is_validated, normalize_provenance
from .units import validate_unit


ParameterValue = Union[float, int, str]

_IDENTIFIER_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")

_ALLOWED_TOP_LEVEL_KEYS = frozenset({"meta", "parameters"})

_REQUIRED_META_KEYS = (
    "model_id",
    "version",
    "parameter_policy",
)

_ALLOWED_META_KEYS = frozenset(
    {
        "model_id",
        "version",
        "status",
        "parameter_policy",
        "description",
    }
)

_REQUIRED_PARAMETER_KEYS = (
    "value",
    "unit",
    "provenance",
    "source",
    "uncertainty",
    "notes",
)

_ALLOWED_PARAMETER_KEYS = frozenset(
    {
        "value",
        "unit",
        "provenance",
        "source",
        "uncertainty",
        "lower_bound",
        "upper_bound",
        "notes",
    }
)


def _context(group: Optional[str] = None, symbol: Optional[str] = None) -> str:
    if group is not None and symbol is not None:
        return f"parameter '{group}.{symbol}'"
    if group is not None:
        return f"group '{group}'"
    return "configuration"


def _validate_identifier(value: object, kind: str, context: str) -> str:
    if not isinstance(value, str):
        raise ParameterSchemaError(
            f"{context}: {kind} must be a string, got {type(value).__name__}."
        )

    stripped = value.strip()

    if not _IDENTIFIER_RE.match(stripped):
        raise ParameterSchemaError(
            f"{context}: {kind} '{value}' must match {_IDENTIFIER_RE.pattern}."
        )

    return stripped


def _clean_required_text(value: object, field_name: str, context: str) -> str:
    if not isinstance(value, str):
        raise ParameterSchemaError(
            f"{context}: {field_name} must be a string, got {type(value).__name__}."
        )

    stripped = value.strip()

    if not stripped:
        raise ParameterSchemaError(
            f"{context}: {field_name} must not be empty."
        )

    return stripped


def _clean_optional_text(value: object, field_name: str, context: str) -> Optional[str]:
    if value is None:
        return None

    if not isinstance(value, str):
        raise ParameterSchemaError(
            f"{context}: {field_name} must be a string or null, got {type(value).__name__}."
        )

    stripped = value.strip()

    if not stripped:
        return None

    return stripped


def _as_optional_finite_float(value: object, field_name: str, context: str) -> Optional[float]:
    if value is None:
        return None

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ParameterSchemaError(
            f"{context}: {field_name} must be numeric or null, got {type(value).__name__}."
        )

    number = float(value)

    if not math.isfinite(number):
        raise ParameterSchemaError(
            f"{context}: {field_name} must be finite."
        )

    return number


def _require_mapping(value: object, context: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ParameterSchemaError(
            f"{context} must be a mapping, got {type(value).__name__}."
        )
    return value


@dataclass(frozen=True)
class Parameter:
    """
    A single validated parameter.

    A parameter may be numeric or categorical.

    Categorical parameters may not carry numeric uncertainty or bounds.
    """

    symbol: str
    value: ParameterValue
    unit: str
    provenance: Provenance
    source: Optional[str] = None
    uncertainty: Optional[float] = None
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        context = _context(symbol=self.symbol)

        symbol = _validate_identifier(self.symbol, "parameter symbol", context)
        object.__setattr__(self, "symbol", symbol)

        # Validate and normalize value.
        if isinstance(self.value, bool):
            raise ParameterTypeError(
                f"{context}: boolean values are not allowed."
            )

        if isinstance(self.value, str):
            stripped_value = self.value.strip()
            if not stripped_value:
                raise ParameterSchemaError(
                    f"{context}: categorical value must not be empty."
                )

            object.__setattr__(self, "value", stripped_value)

            if (
                self.uncertainty is not None
                or self.lower_bound is not None
                or self.upper_bound is not None
            ):
                raise ParameterSchemaError(
                    f"{context}: categorical parameters may not have numeric uncertainty or bounds."
                )

        elif isinstance(self.value, (int, float)):
            numeric_value = float(self.value)

            if not math.isfinite(numeric_value):
                raise ParameterSchemaError(
                    f"{context}: numeric value must be finite."
                )

            object.__setattr__(self, "value", numeric_value)

        else:
            raise ParameterTypeError(
                f"{context}: value must be numeric or string, got {type(self.value).__name__}."
            )

        # Validate unit.
        unit = validate_unit(self.unit)
        object.__setattr__(self, "unit", unit)

        # Validate provenance.
        provenance = normalize_provenance(self.provenance)
        object.__setattr__(self, "provenance", provenance)

        # Clean optional text metadata.
        source = _clean_optional_text(self.source, "source", context)
        object.__setattr__(self, "source", source)

        notes = _clean_optional_text(self.notes, "notes", context)
        object.__setattr__(self, "notes", notes)

        # Validate uncertainty.
        uncertainty = _as_optional_finite_float(self.uncertainty, "uncertainty", context)
        if uncertainty is not None and uncertainty < 0.0:
            raise ParameterSchemaError(
                f"{context}: uncertainty must be non-negative."
            )
        object.__setattr__(self, "uncertainty", uncertainty)

        # Validate bounds.
        lower_bound = _as_optional_finite_float(self.lower_bound, "lower_bound", context)
        upper_bound = _as_optional_finite_float(self.upper_bound, "upper_bound", context)

        if lower_bound is not None and upper_bound is not None:
            if lower_bound > upper_bound:
                raise ParameterBoundsError(
                    f"{context}: lower_bound must be <= upper_bound."
                )

        if self.is_numeric:
            numeric_value = float(self.value)

            if lower_bound is not None and numeric_value < lower_bound:
                raise ParameterBoundsError(
                    f"{context}: value {numeric_value} is below lower_bound {lower_bound}."
                )

            if upper_bound is not None and numeric_value > upper_bound:
                raise ParameterBoundsError(
                    f"{context}: value {numeric_value} is above upper_bound {upper_bound}."
                )

        object.__setattr__(self, "lower_bound", lower_bound)
        object.__setattr__(self, "upper_bound", upper_bound)

        # Validated provenance requires explicit supporting metadata.
        if is_validated(provenance) and not (source or notes):
            raise InvalidProvenanceError(
                f"{context}: provenance '{provenance.value}' requires non-empty source or notes."
            )

    @property
    def is_numeric(self) -> bool:
        return isinstance(self.value, (int, float)) and not isinstance(self.value, bool)

    @property
    def is_categorical(self) -> bool:
        return isinstance(self.value, str)

    @property
    def validated(self) -> bool:
        return is_validated(self.provenance)

    def numeric_value(self) -> float:
        if not self.is_numeric:
            raise ParameterTypeError(
                f"parameter '{self.symbol}' is categorical and has no numeric value."
            )
        return float(self.value)


@dataclass(frozen=True)
class ParameterSet:
    """
    A validated collection of parameter groups.
    """

    model_id: str
    version: str
    parameter_policy: str
    status: Optional[str] = None
    description: Optional[str] = None
    groups: Mapping[str, Mapping[str, Parameter]] = field(default_factory=dict)

    @property
    def group_names(self) -> tuple[str, ...]:
        return tuple(self.groups.keys())

    def parameters(self) -> Iterator[Parameter]:
        for group in self.groups.values():
            yield from group.values()

    def get_group(self, group: str) -> Mapping[str, Parameter]:
        try:
            return self.groups[group]
        except KeyError as exc:
            raise ParameterMissingError(f"Parameter group '{group}' not found.") from exc

    def get(self, group: str, symbol: str) -> Parameter:
        group_mapping = self.get_group(group)

        try:
            return group_mapping[symbol]
        except KeyError as exc:
            raise ParameterMissingError(
                f"Parameter '{group}.{symbol}' not found."
            ) from exc

    def numeric_value(self, group: str, symbol: str) -> float:
        return self.get(group, symbol).numeric_value()

    def unit(self, group: str, symbol: str) -> str:
        return self.get(group, symbol).unit

    def provenance(self, group: str, symbol: str) -> Provenance:
        return self.get(group, symbol).provenance

    def validate_units(self) -> None:
        for parameter in self.parameters():
            validate_unit(parameter.unit)

    def validate_bounds(self) -> None:
        for parameter in self.parameters():
            if not parameter.is_numeric:
                if (
                    parameter.uncertainty is not None
                    or parameter.lower_bound is not None
                    or parameter.upper_bound is not None
                ):
                    raise ParameterSchemaError(
                        f"parameter '{parameter.symbol}' is categorical and may not have numeric metadata."
                    )
                continue

            lower = parameter.lower_bound
            upper = parameter.upper_bound

            if lower is not None and upper is not None and lower > upper:
                raise ParameterBoundsError(
                    f"parameter '{parameter.symbol}' has lower_bound > upper_bound."
                )

            value = float(parameter.value)

            if lower is not None and value < lower:
                raise ParameterBoundsError(
                    f"parameter '{parameter.symbol}' is below lower_bound."
                )

            if upper is not None and value > upper:
                raise ParameterBoundsError(
                    f"parameter '{parameter.symbol}' is above upper_bound."
                )

    def validate_provenance(self) -> None:
        for parameter in self.parameters():
            if parameter.provenance == Provenance.ASSUMED and parameter.validated:
                raise InvalidProvenanceError(
                    f"parameter '{parameter.symbol}' is assumed but marked validated."
                )

            if parameter.validated and not (parameter.source or parameter.notes):
                raise InvalidProvenanceError(
                    f"parameter '{parameter.symbol}' has validated provenance but no source or notes."
                )


def _parameter_from_raw(group: str, symbol: str, raw: object) -> Parameter:
    context = _context(group=group, symbol=symbol)

    raw_mapping = _require_mapping(raw, context)

    unknown_keys = set(raw_mapping.keys()) - _ALLOWED_PARAMETER_KEYS
    if unknown_keys:
        raise ParameterSchemaError(
            f"{context}: unknown keys {sorted(unknown_keys)}. "
            f"Allowed keys are {sorted(_ALLOWED_PARAMETER_KEYS)}."
        )

    missing_keys = [key for key in _REQUIRED_PARAMETER_KEYS if key not in raw_mapping]
    if missing_keys:
        raise ParameterSchemaError(
            f"{context}: missing required keys {sorted(missing_keys)}."
        )

    return Parameter(
        symbol=symbol,
        value=raw_mapping["value"],
        unit=raw_mapping["unit"],
        provenance=raw_mapping["provenance"],
        source=raw_mapping["source"],
        uncertainty=raw_mapping["uncertainty"],
        lower_bound=raw_mapping.get("lower_bound"),
        upper_bound=raw_mapping.get("upper_bound"),
        notes=raw_mapping["notes"],
    )


def load_parameter_set_from_dict(raw: object) -> ParameterSet:
    """
    Load and validate a ParameterSet from a parsed YAML dictionary.
    """
    root = _require_mapping(raw, "root configuration")

    unknown_top_level = set(root.keys()) - _ALLOWED_TOP_LEVEL_KEYS
    if unknown_top_level:
        raise ParameterSchemaError(
            f"Unknown top-level keys {sorted(unknown_top_level)}. "
            f"Allowed keys are {sorted(_ALLOWED_TOP_LEVEL_KEYS)}."
        )

    meta_raw = root.get("meta")
    if meta_raw is None:
        raise ParameterSchemaError("Missing required top-level key 'meta'.")

    meta = _require_mapping(meta_raw, "meta")

    unknown_meta = set(meta.keys()) - _ALLOWED_META_KEYS
    if unknown_meta:
        raise ParameterSchemaError(
            f"Unknown meta keys {sorted(unknown_meta)}. "
            f"Allowed keys are {sorted(_ALLOWED_META_KEYS)}."
        )

    missing_meta = [key for key in _REQUIRED_META_KEYS if key not in meta]
    if missing_meta:
        raise ParameterSchemaError(
            f"Missing required meta keys {sorted(missing_meta)}."
        )

    model_id = _clean_required_text(meta.get("model_id"), "meta.model_id", "meta")
    version = _clean_required_text(meta.get("version"), "meta.version", "meta")
    parameter_policy = _clean_required_text(
        meta.get("parameter_policy"),
        "meta.parameter_policy",
        "meta",
    )
    status = _clean_optional_text(meta.get("status"), "meta.status", "meta")
    description = _clean_optional_text(
        meta.get("description"),
        "meta.description",
        "meta",
    )

    parameters_raw = root.get("parameters")
    if parameters_raw is None:
        raise ParameterSchemaError("Missing required top-level key 'parameters'.")

    parameters_mapping = _require_mapping(parameters_raw, "parameters")

    if not parameters_mapping:
        raise ParameterSchemaError("'parameters' must contain at least one group.")

    groups: dict[str, dict[str, Parameter]] = {}

    for raw_group_name, raw_group in parameters_mapping.items():
        group_name = _validate_identifier(
            raw_group_name,
            "group name",
            _context(group=str(raw_group_name)),
        )

        group_mapping = _require_mapping(raw_group, _context(group=group_name))

        if not group_mapping:
            raise ParameterSchemaError(
                f"group '{group_name}' must contain at least one parameter."
            )

        parameters: dict[str, Parameter] = {}

        for raw_symbol, raw_parameter in group_mapping.items():
            symbol = _validate_identifier(
                raw_symbol,
                "parameter name",
                _context(group=group_name),
            )

            parameters[symbol] = _parameter_from_raw(
                group=group_name,
                symbol=symbol,
                raw=raw_parameter,
            )

        groups[group_name] = parameters

    return ParameterSet(
        model_id=model_id,
        version=version,
        parameter_policy=parameter_policy,
        status=status,
        description=description,
        groups=groups,
    )


def load_parameter_set(path: Union[str, Path]) -> ParameterSet:
    """
    Load and validate configs/m3/parameters.yaml.
    """
    config_path = Path(path)

    if not config_path.is_file():
        raise ParameterMissingError(
            f"Parameter configuration file not found: {config_path}"
        )

    try:
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ParameterSchemaError(
            f"Failed to parse YAML file {config_path}: {exc}"
        ) from exc

    if raw is None:
        raise ParameterSchemaError(
            f"Parameter configuration file is empty: {config_path}"
        )

    parameter_set = load_parameter_set_from_dict(raw)

    # Explicit schema-level validation after construction.
    parameter_set.validate_units()
    parameter_set.validate_bounds()
    parameter_set.validate_provenance()

    return parameter_set
