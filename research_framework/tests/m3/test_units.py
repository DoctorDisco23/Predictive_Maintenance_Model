import pytest

from m3_digital_twin.errors import UnitConsistencyError
from m3_digital_twin.units import KNOWN_UNITS, check_unit, validate_unit


def test_all_known_units_validate():
    for unit in KNOWN_UNITS:
        assert validate_unit(unit) == unit


@pytest.mark.parametrize(
    "bad_unit",
    [
        "",
        "   ",
        "not_a_unit",
        None,
        3,
        "meters_per_second",
    ],
)
def test_invalid_units_raise(bad_unit):
    with pytest.raises(UnitConsistencyError):
        validate_unit(bad_unit)


def test_check_unit_accepts_identical_units():
    assert check_unit("s", "s") == "s"


def test_check_unit_rejects_mismatch():
    with pytest.raises(UnitConsistencyError):
        check_unit("s", "m")
