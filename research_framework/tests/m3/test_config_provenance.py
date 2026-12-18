from m3_digital_twin.provenance import Provenance


def test_all_current_parameters_are_assumed(parameter_set):
    non_assumed = [
        parameter
        for parameter in parameter_set.parameters()
        if parameter.provenance != Provenance.ASSUMED
    ]

    assert non_assumed == [], (
        "M3.2 expects all current parameters to be assumed. "
        "If this changes, provenance must be reviewed explicitly."
    )


def test_assumed_parameters_are_not_validated(parameter_set):
    for parameter in parameter_set.parameters():
        if parameter.provenance == Provenance.ASSUMED:
            assert not parameter.validated


def test_no_validated_parameter_without_source_or_notes(parameter_set):
    for parameter in parameter_set.parameters():
        if parameter.validated:
            assert parameter.source or parameter.notes


def test_parameter_policy_is_provisional(parameter_set):
    assert parameter_set.parameter_policy == (
        "provisional_until_provenance_or_calibration"
    )
