"""
M3 configuration and schema errors.

This module contains only error types for configuration, schema,
provenance, units, and parameter validation.

It intentionally contains no physics or control logic.
"""


class M3ConfigurationError(Exception):
    """Base class for M3 configuration/schema errors."""


class ParameterMissingError(M3ConfigurationError):
    """Raised when a required parameter group or symbol is missing."""


class ParameterSchemaError(M3ConfigurationError):
    """Raised when the parameter schema is invalid or inconsistent."""


class ParameterTypeError(M3ConfigurationError):
    """Raised when a parameter value is accessed with the wrong type."""


class ParameterBoundsError(M3ConfigurationError):
    """Raised when numeric parameter bounds are invalid or violated."""


class InvalidProvenanceError(M3ConfigurationError):
    """Raised when provenance metadata is invalid or insufficient."""


class UnitConsistencyError(M3ConfigurationError):
    """Raised when a declared unit is unknown or inconsistent."""


class StateConstraintError(M3ConfigurationError):
    """Reserved for future state metadata constraint errors."""


class NotImplementedPhysicsError(M3ConfigurationError):
    """Raised if physics functionality is called before it is implemented."""
