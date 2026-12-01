from typing import Union

from requests import Response

from qa_core.api.betting.betting_api_base import BettingApiBase


class BettingApiBalance(BettingApiBase):
    def get_balance(self) -> Union[dict, Response]:
        api_response: dict = self.get(self.api_url, self.resources.balance, {})

        return api_response

    def reset_balance(self) -> Union[dict, Response]:
        api_response: dict = self.post(
            self.api_url, self.resources.reset_balance, {}, request_body=None
        )

        return api_response
