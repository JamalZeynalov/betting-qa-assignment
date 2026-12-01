from abc import ABC
from json import JSONDecodeError
from typing import List, Union

import requests
from hamcrest import assert_that

from qa_core.reporting.allure_helpers import (
    attach_json_to_allure,
    attach_text_to_allure,
)


def _log_unsuccessful_request(response: requests.Response) -> None:
    """Log unsuccessful request to Allure report"""
    if not response.ok:
        # attach request and response:
        attach_json_to_allure(response.request.body, "request_body")
        attach_text_to_allure(response.text, "response_body")


class BaseApiMethods(ABC):
    @staticmethod
    def _check_ok_status(response: requests.Response) -> Union[dict, List[dict]]:
        """Check API response status code and return its response body.

        Parameters
        ----------
        response : Response object
        """
        _log_unsuccessful_request(response)
        assert_that(
            response.ok,
            f"{response.request.method} API request is failed "
            f"with status code {response.status_code}.\n"
            f"URL: \n{response.request.url}\n"
            f"Body: \n{response.request.body}\n"
            f"Error message: \n{response.content}\n",
        )

        try:
            # 204 status code has no JSON content, but it is still a valid response
            if response.ok and not response.content:
                response_ = {}
            else:
                response_ = response.json()
        except JSONDecodeError as e:
            attach_text_to_allure(response.content, "response_content")
            raise Exception(
                f"Cannot parse JSON from API response.\n"
                f"Request to: {response.request.url}\n"
                f"Actual response content is attached as 'response_content.txt'"
            ) from e

        return response_
