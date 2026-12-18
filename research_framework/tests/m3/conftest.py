from pathlib import Path

import pytest


RESEARCH_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = RESEARCH_ROOT / "configs" / "m3" / "parameters.yaml"


@pytest.fixture(scope="session")
def research_root() -> Path:
    return RESEARCH_ROOT


@pytest.fixture(scope="session")
def config_path() -> Path:
    return CONFIG_PATH


@pytest.fixture(scope="session")
def parameter_set():
    from m3_digital_twin.parameters import load_parameter_set

    return load_parameter_set(CONFIG_PATH)
