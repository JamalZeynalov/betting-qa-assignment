import allure
import pytest

from qa_core.api.resources import BETTING_API_RESOURCES
from qa_core.reporting.allure_annotations import application, automated_by, endpoint
from steps.api.auth_steps import given_user_is_authenticated_to_betting_api
from steps.api.matches_steps import given_first_upcoming_match
from steps.api.place_bet_steps import when_user_places_bet_via_api
from steps.api.place_bet_verification_steps import (
    then_bet_is_rejected_with_validation_error,
    then_user_balance_is_unchanged,
)
from utils.constants.betting import Selection


@pytest.mark.negative
@pytest.mark.api
@pytest.mark.xdist_group("spending")
@allure.title("Place Bet API Rejects Stakes That Are Not Allowed")
@allure.epic("Betting")
@application("Sports Betting API")
@allure.feature("Single Bet Placement")
@endpoint(BETTING_API_RESOURCES.place_bet)
@automated_by("Jamal Zeinalov")
@allure.description(
    "Why automated: stake validation is a money rule that must hold on the backend. "
    "The UI blocks these values, so only an API test can prove the backend rejects them "
    "when the UI is bypassed. The balance is reset before each case, so a rejected bet "
    "is checked against a known balance and does not depend on other tests."
)
@pytest.mark.parametrize(
    "stake,expected_error",
    [
        (-10, "invalid_stake_min"),
        (0, "invalid_stake_min"),
        (0.99, "invalid_stake_min"),
        (100.01, "invalid_stake_max"),
        (1.001, "invalid_stake_precision"),
    ],
    ids=["negative", "zero", "below_minimum", "above_maximum", "too_many_decimals"],
)
def test_place_bet_rejects_not_allowed_stake(
    betting_api,
    default_user,
    default_user_balance_reset,
    matches,
    stake,
    expected_error,
):
    given_user_is_authenticated_to_betting_api(betting_api, default_user)

    match = given_first_upcoming_match(matches)

    response = when_user_places_bet_via_api(betting_api, match, Selection.HOME, stake)

    then_bet_is_rejected_with_validation_error(response, expected_error)

    then_user_balance_is_unchanged(betting_api, default_user_balance_reset)
