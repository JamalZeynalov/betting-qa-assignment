from typing import List, Union

from requests import Response

from qa_core.api.betting.betting_api_base import BettingApiBase


class BettingApiMatches(BettingApiBase):
    def get_matches(self) -> Union[List[dict], Response]:
        api_response: List[dict] = self.get(self.api_url, self.resources.matches, {})

        return api_response
