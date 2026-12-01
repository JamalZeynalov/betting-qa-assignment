from typing import Union

from requests import Response

from qa_core.api.applications import BettingAPI
from qa_core.api_models.betting.bets import PlaceBetRequest
from qa_core.api_models.betting.matches import MatchResponse
from qa_core.reporting.allure_annotations import decor_when
from qa_core.reporting.allure_helpers import (
    attach_json_to_allure,
    attach_text_to_allure,
)
from utils.constants.betting import Selection


@decor_when("User places '{2}' bet with stake '{3}' on '{1.id}' match via API")
def when_user_places_bet_via_api(
    api: BettingAPI,
    match: MatchResponse,
    selection: Selection,
    stake: Union[int, float],
) -> Response:
    bet_request = PlaceBetRequest(
        matchId=match.id, selection=selection.value, stake=stake
    )
    attach_json_to_allure(bet_request, "place_bet_request")

    response = api.raw.bets.place_bet(bet_request)
    attach_text_to_allure(
        f"{response.status_code}\n{response.text}", "place_bet_response"
    )

    return response
