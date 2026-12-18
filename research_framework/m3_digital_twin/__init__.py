"""
M3 digital twin package.

M3.2 contains only parameter/provenance infrastructure.

This package deliberately does NOT contain:
- ODEs,
- controller laws,
- physical subsystem equations,
- sensor/network models,
- ML/NLP/fusion logic,
- RUL/prognostic logic.
"""

__all__ = [
    "errors",
    "provenance",
    "units",
    "parameters",
]

__version__ = "0.1.0"
