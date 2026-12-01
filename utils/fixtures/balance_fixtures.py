"""Fixtures for tests that spend the user balance.

Every test that places a bet or checks the balance (UI or API) must:
- use a "*_balance_reset" fixture of its user (the balance is restored before the test);
- be marked with @pytest.mark.xdist_group("spending"), so tests of the same user
  that spend money never run in parallel (the group is split by user in hooks).

Read-only tests don't need it.

Nothing is assumed to be stable: the balance is always read from GET /api/balance
(the reset response may differ from the persisted balance, see Swagger).
"""

import pytest

from qa_core.api.applications import BettingAPI
from qa_core.api_models.betting.balance import BalanceResponse
from qa_core.api_models.common import to_model
from qa_core.environment import Environment
from qa_core.reporting.allure_annotations import step
from qa_core.users import UserCredentials


@pytest.fixture
def default_user_balance_reset(
    env: Environment, default_user: UserCredentials
) -> BalanceResponse:
    """Reset the balance of the default user before the test
    and return the actual (persisted) balance
    """
    api = BettingAPI(env)
    api.authenticate_user(default_user)

    with step(f"Reset balance of '{default_user}' to the initial value"):
        api.safe.balance.reset_balance()

    with step(f"Get actual balance of '{default_user}'"):
        response = api.safe.balance.get_balance()

    return to_model(BalanceResponse, response)
