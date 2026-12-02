from typing import Union

from qa_core.api_models.betting.matches import MatchResponse
from qa_core.reporting.allure_annotations import decor_when
from ui.applications.betting import Betting
from utils.constants.betting import ODDS_BUTTON_LABELS, Selection


@decor_when("User selects '{2}' odds of '{1.homeTeam} vs {1.awayTeam}' match")
def when_user_selects_odds_of_match(
    app: Betting, match: MatchResponse, selection: Selection
) -> float:
    """Click the odds button of the selection on the match card.

    Returns:
        Odds shown on the selected button.
    """
    match_card = app.main_page.get_match_card(match.id)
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
