from typing import Union

from requests import Response

from qa_core.api.betting.betting_api_base import BettingApiBase
from qa_core.api_models.betting.bets import PlaceBetRequest


class BettingApiBets(BettingApiBase):
    def place_bet(self, bet_request: PlaceBetRequest) -> Union[dict, Response]:
        api_response: dict = self.post(
            self.api_url, self.resources.place_bet, {}, request_body=bet_request.dict
        )

        return api_response
