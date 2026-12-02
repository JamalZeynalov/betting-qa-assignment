from typing import Union

from qa_core.reporting.allure_annotations import decor_given, decor_when, empty_step
from ui.applications.betting import Betting
from ui.blocks.betting.match_card_block import MatchCardBlock
from utils.constants.betting import ODDS_BUTTON_LABELS, Selection


@decor_given("First upcoming Match card is selected on the page")
def given_first_upcoming_match_card(app: Betting) -> MatchCardBlock:
    """Pick the first match with the UPCOMING badge in the match list.

    Args:
        app: Betting application (the main page is open).

    Returns:
        Match card of the first upcoming match.
    """
    match_card = app.main_page.first_upcoming_match_card
    empty_step(f"Match: '{match_card.home_team.text} vs {match_card.away_team.text}'")

    return match_card


@decor_when("User selects '{1}' odds of the match")
def when_user_selects_odds_of_match(
    match_card: MatchCardBlock, selection: Selection
) -> float:
    """Click the odds button of the selection on the match card.

    Returns:
        Odds shown on the selected button.
    """
    odds = float(match_card.get_odds_value(ODDS_BUTTON_LABELS[selection]).text)
    match_card.get_odds_button(ODDS_BUTTON_LABELS[selection]).click()

    return odds


@decor_when("User enters stake '{1}' in the bet slip")
def when_user_enters_stake_in_bet_slip(app: Betting, stake: Union[int, float]):
    app.main_page.bet_slip.stake_field.type_text(f"{stake:.2f}")


@decor_when("User places the bet")
def when_user_places_bet(app: Betting):
    app.main_page.bet_slip.place_bet_button.click()
    app.main_page.wait_for_bet_result()
