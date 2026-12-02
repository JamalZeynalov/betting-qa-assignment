import allure
import pytest

from qa_core.api.resources import BETTING_API_RESOURCES
from qa_core.reporting.allure_annotations import application, automated_by, endpoint
from steps.api.auth_steps import given_user_is_authenticated_for_betting_api
from steps.api.balance_steps import given_user_current_balance
from steps.api.balance_verification_steps import then_user_balance_is_unchanged
from steps.api.common_verification_steps import (
    then_api_response_error_node_has_expected_message,
    then_api_response_has_expected_error_message,
    then_api_response_has_status_code,
)
from steps.api.matches_steps import given_first_upcoming_match
from steps.api.place_bet_steps import when_user_tries_to_place_bet
from steps.api.place_bet_verification_steps import then_bet_is_not_placed
from utils.constants.betting import Selection


@pytest.mark.negative
@pytest.mark.api
@pytest.mark.xdist_group("spending")
@allure.title("User tries to place a Bet with a not allowed Stake")
@allure.epic("Betting")
@application("Sports Betting API")
@allure.feature("Single Bet Placement")
@endpoint(BETTING_API_RESOURCES.place_bet)
@automated_by("Jamal Zeinalov")
@pytest.mark.parametrize(
    "stake,expected_error,expected_message",
    [
        pytest.param(
            -10, "invalid_stake_min", "Stake must be at least 1.00.", id="negative"
        ),
        pytest.param(0, "invalid_stake_min", "Stake must be at least 1.00.", id="zero"),
        pytest.param(
            0.99,
            "invalid_stake_min",
            "Stake must be at least 1.00.",
            id="below_minimum",
        ),
        pytest.param(
            100.01,
            "invalid_stake_max",
            "Stake must be at most 100.00.",
            id="above_maximum",
        ),
        pytest.param(
            1.001,
            "invalid_stake_precision",
            "Stake can have up to 2 decimal places.",
            id="too_many_decimals",
        ),
    ],
)
@allure.description(
    "Why automated: stake validation is a money rule that must hold on the backend. "
    "The UI blocks these values, so only an API test can prove the backend rejects them "
    "when the UI is bypassed. The balance is reset before each case, so a rejected bet "
    "is checked against a known balance and does not depend on other tests."
)
def test_user_tries_to_place_bet_with_not_allowed_stake(
    betting_api,
    default_user,
    default_user_balance_reset,
    matches,
    stake,
    expected_error,
    expected_message,
):
    given_user_is_authenticated_for_betting_api(betting_api, default_user)
    initial_balance = given_user_current_balance(betting_api)
    match = given_first_upcoming_match(matches)

    response = when_user_tries_to_place_bet(betting_api, match, Selection.HOME, stake)

    then_bet_is_not_placed(response)
    then_api_response_has_status_code(response, 422)
    then_api_response_error_node_has_expected_message(response, expected_error)
    then_api_response_has_expected_error_message(response, expected_message)
    then_user_balance_is_unchanged(betting_api, initial_balance)
