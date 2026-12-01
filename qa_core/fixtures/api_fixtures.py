from typing import List

import pytest

from qa_core.api.applications import BettingAPI
from qa_core.api_models.betting.matches import MatchResponse
from qa_core.api_models.common import to_model
from qa_core.environment import Environment
from qa_core.users import UserCredentials


@pytest.fixture
def betting_api(env: Environment) -> BettingAPI:
    """Not authenticated Betting API client. Authenticate a user in a "given" step"""
    return BettingAPI(env)


@pytest.fixture(scope="module")
def matches(env: Environment, default_user: UserCredentials) -> List[MatchResponse]:
    """Match catalog (read-only data, shared by all tests of a module)"""
    api = BettingAPI(env)
    api.authenticate_user(default_user)
    response = api.safe.matches.get_matches()
    assert response, "Match catalog is empty"

    return [to_model(MatchResponse, match) for match in response]
