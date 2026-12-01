import pytest

from qa_core.environment import Environment


@pytest.fixture(scope="session")
def env() -> Environment:
    return Environment()
