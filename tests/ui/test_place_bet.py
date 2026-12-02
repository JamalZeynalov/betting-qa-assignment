import allure
import pytest

from qa_core.reporting.allure_annotations import application, automated_by
from steps.api.matches_steps import given_first_upcoming_match
from steps.ui.auth_steps import given_user_is_logged_in_to_app
from steps.ui.place_bet_steps import (
    when_user_enters_stake_in_bet_slip,
    when_user_places_bet,
    when_user_selects_odds_of_match,
)
from steps.ui.place_bet_verification_steps import (
    then_bet_receipt_matches_placed_bet,
    then_header_balance_is_reduced_by_stake,
)


@pytest.mark.positive
@pytest.mark.smoke
@pytest.mark.ui
@pytest.mark.xdist_group("spending")
@allure.title("User Places Single Bet On Upcoming Match")
@allure.epic("Betting")
@application("Sports Betting Web")
@allure.feature("Single Bet Placement")
@automated_by("Jamal Zeinalov")
@allure.description(
    "Why automated: the core revenue journey and the only flow that crosses odds selection, "
    "the bet slip, bet placement, the receipt and the balance. One E2E test on the UI level; "
    "business rules are covered on the API level."
)
def test_user_places_single_bet_on_upcoming_match(
    betting_app,
    default_user,
    default_user_balance_reset,
    matches,
    random_selection,
    random_stake,
):
    match = given_first_upcoming_match(matches)
    given_user_is_logged_in_to_app(betting_app, default_user)

    odds = when_user_selects_odds_of_match(betting_app, match, random_selection)
    when_user_enters_stake_in_bet_slip(betting_app, random_stake)
    when_user_places_bet(betting_app)

    then_bet_receipt_matches_placed_bet(
        betting_app, match, stake=random_stake, odds=odds
    )
    then_header_balance_is_reduced_by_stake(
        betting_app, default_user_balance_reset, random_stake
    )
