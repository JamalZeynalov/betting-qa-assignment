import random

import pytest

from utils.constants.betting import Selection


@pytest.fixture
def random_selection() -> Selection:
    return random.choice(list(Selection))


@pytest.fixture
def random_stake() -> int:
    """Whole euros within the stake limits. The balance is reset before a test that spends money"""
    return random.randint(1, 100)
