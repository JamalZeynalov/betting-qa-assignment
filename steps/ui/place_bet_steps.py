from typing import Union

from qa_core.api_models.betting.matches import MatchResponse
from qa_core.reporting.allure_annotations import decor_when, empty_step
from ui.applications.betting import Betting
from utils.constants.betting import ODDS_BUTTON_LABELS, Selection


@decor_when("User selects the highest odds of '{1.homeTeam} vs {1.awayTeam}' match")
def when_user_selects_highest_odds_of_match(
    app: Betting, match: MatchResponse
) -> Selection:
    odds = {
        Selection.HOME: match.odds.home,
        Selection.DRAW: match.odds.draw,
        Selection.AWAY: match.odds.away,
    }
    selection = max(odds, key=odds.get)
    empty_step(f"Selection: '{selection}', odds: {odds[selection]}")

    app.main_page.get_match_card(match.id).select_odds(ODDS_BUTTON_LABELS[selection])

    return selection


@decor_when("User enters stake '{1}' in the bet slip")
def when_user_enters_stake(app: Betting, stake: Union[int, float]):
    app.main_page.bet_slip.enter_stake(f"{stake:.2f}")


@decor_when("User places the bet")
def when_user_places_bet(app: Betting):
    app.main_page.bet_slip.place_bet()
    app.main_page.wait_for_bet_result()
