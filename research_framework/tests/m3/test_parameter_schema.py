import pytest

from m3_digital_twin.errors import (
    InvalidProvenanceError,
    ParameterBoundsError,
    ParameterMissingError,
    ParameterSchemaError,
    ParameterTypeError,
    UnitConsistencyError,
)
from m3_digital_twin.parameters import (
    Parameter,
    load_parameter_set_from_dict,
)
from m3_digital_twin.units import validate_unit


EXPECTED_GROUPS = {
    "solver",
    "simulation",
    "shaft",
    "actuator",
    "gas_turbine",
    "propeller",
    "hull",
    "control",
    "degradation_hooks",
}


def test_config_file_exists(config_path):
    assert config_path.is_file(), (
        "configs/m3/parameters.yaml must exist. "
        "Use the M3.1-approved YAML unchanged."
    )


def test_meta_fields(parameter_set):
    assert parameter_set.model_id == "m3_ship_propulsion_twin"
    assert parameter_set.version == "0.1.0"
    assert parameter_set.parameter_policy == (
        "provisional_until_provenance_or_calibration"
    )


def test_expected_groups_present(parameter_set):
    assert set(parameter_set.group_names) == EXPECTED_GROUPS


def test_every_parameter_has_known_unit(parameter_set):
    for parameter in parameter_set.parameters():
        validate_unit(parameter.unit)


def test_numeric_accessor(parameter_set):
    value = parameter_set.numeric_value("shaft", "I_eq_kg_m2")
    assert isinstance(value, float)
    assert value > 0.0


def test_categorical_parameter_accessor(parameter_set):
    parameter = parameter_set.get("solver", "method")

    assert parameter.is_categorical
    assert parameter.value == "RK45"

    with pytest.raises(ParameterTypeError):
        parameter.numeric_value()


def test_missing_group_raises(parameter_set):
    with pytest.raises(ParameterMissingError):
        parameter_set.get("missing_group", "some_parameter")


def test_missing_symbol_raises(parameter_set):
    with pytest.raises(ParameterMissingError):
        parameter_set.get("shaft", "missing_parameter")


def test_missing_top_level_parameters_raises():
    bad_config = {
        "meta": {
            "model_id": "test",
            "version": "0.0.1",
            "parameter_policy": "test_policy",
        }
    }

    with pytest.raises(ParameterSchemaError):
        load_parameter_set_from_dict(bad_config)


def _numeric_parameter(**overrides) -> Parameter:
    defaults = dict(
        symbol="tau_f_s",
        value=0.2,
        unit="s",
        provenance="assumed",
        source=None,
        uncertainty=None,
        lower_bound=0.01,
        upper_bound=5.0,
        notes="Test parameter.",
    )
    defaults.update(overrides)
    return Parameter(**defaults)


@pytest.mark.parametrize(
    "value, lower, upper",
    [
        (0.0, 0.1, 1.0),
        (2.0, 0.0, 1.0),
    ],
)
def test_value_outside_bounds_raises(value, lower, upper):
    with pytest.raises(ParameterBoundsError):
        _numeric_parameter(value=value, lower_bound=lower, upper_bound=upper)


def test_nan_value_raises():
    with pytest.raises(ParameterSchemaError):
        _numeric_parameter(value=float("nan"))


def test_infinite_value_raises():
    with pytest.raises(ParameterSchemaError):
        _numeric_parameter(value=float("inf"))


def test_invalid_provenance_raises():
    with pytest.raises(InvalidProvenanceError):
        _numeric_parameter(provenance="magic")


def test_unknown_unit_raises():
    with pytest.raises(UnitConsistencyError):
        _numeric_parameter(unit="furlong")


def test_categorical_parameter_cannot_have_bounds():
    with pytest.raises(ParameterSchemaError):
        Parameter(
            symbol="method",
            value="RK45",
            unit="category",
            provenance="assumed",
            source=None,
            uncertainty=None,
            lower_bound=0.0,
            upper_bound=1.0,
            notes=None,
        )


def test_categorical_parameter_cannot_have_uncertainty():
    with pytest.raises(ParameterSchemaError):
        Parameter(
            symbol="method",
            value="RK45",
            unit="category",
            provenance="assumed",
            source=None,
            uncertainty=0.1,
            lower_bound=None,
            upper_bound=None,
            notes=None,
        )


def test_validated_provenance_requires_source_or_notes():
    with pytest.raises(InvalidProvenanceError):
        _numeric_parameter(
            provenance="sourced",
            source=None,
            notes=None,
        )

    parameter = _numeric_parameter(
        provenance="sourced",
        source="Example source",
        notes=None,
    )

    assert parameter.validated


def test_assumed_provenance_is_not_validated():
    parameter = _numeric_parameter(provenance="assumed")
    assert not parameter.validated
