from abc import abstractmethod
from typing import List, Union

from requests import Response
from requests.auth import AuthBase
from swagger_coverage_py.listener import CoverageListener

from qa_core.api.base.base_api_methods import BaseApiMethods
from qa_core.api.resources import Resources
from qa_core.environment import Environment
from qa_core.helpers.common.wait_time import HTTP_REQUEST_TIMEOUT_SEC

# pylint: disable=too-many-arguments


class BaseMicroserviceApiMethods(BaseApiMethods):
    """Parent class containing common code for all "*API" classes.
    API should be a microservice with Swagger documentation.
    Swagger Coverage report will be generated.
    """

    def __init__(
        self,
        env: Environment,
        auth: AuthBase,
        resources: Resources,
        validate: bool,
    ):
        self.env = env
        self.auth = auth
        self.validate = validate
        self.resources = resources

    @property
    @abstractmethod
    def api_url(self) -> str: ...

    def get(
        self,
        api_url: str,
        resource: str,
        path_params: dict,
        headers: dict = None,
        **query_params,
    ) -> Union[dict, List[dict], Response]:
        """Send GET request and validate response if required

        Parameters
        ----------
        :param api_url:
            URL in format like "https://my-host.com"
        :param resource:
            Resource address starting "base" of Resources
        :param path_params:
            dictionary with path params for URI formatting
        :param headers:
            HTTP headers
        :param query_params:
            Named query parameters as key=value arguments

        Examples:
        ----------
            self.get("https://my-host.com", "/matches", {})

        Returns
        -------
        Response JSON body as dictionary or a list of dictionaries,
        or a raw Response object if validation is turned off
        """
        response = CoverageListener(
            "get",
            api_url,
            raw_path=f"{self.resources.base}{resource}",
            uri_params=path_params,
            auth=self.auth,
            params=query_params,
            headers=headers,
            timeout=HTTP_REQUEST_TIMEOUT_SEC,
        ).response

        return self._check_ok_status(response) if self.validate else response

    def post(
        self,
        api_url: str,
        resource: str,
        path_params: dict,
        request_body: Union[dict, List[dict], None],
        headers: dict = None,
        **query_params,
    ) -> Union[dict, Response]:
        """Send POST request and validate response if required

        Parameters
        ----------
        :param api_url:
            URL in format like "https://my-host.com"
        :param resource:
            Resource address starting "base" of Resources
        :param path_params:
            dictionary with path params for URI formatting
        :param request_body:
            HTTP request body
        :param headers:
            HTTP headers
        :param query_params:
            Named query parameters as key=value arguments

        Examples:
        ----------
            self.post("https://my-host.com", "/place-bet", {}, {"matchId": "..."})

        Returns
        -------
        Response JSON body as dictionary,
        or a raw Response object if validation is turned off
        """
        response = CoverageListener(
            "post",
            api_url,
            raw_path=f"{self.resources.base}{resource}",
            uri_params=path_params,
            auth=self.auth,
            params=query_params,
            headers=headers,
            json=request_body,
            timeout=HTTP_REQUEST_TIMEOUT_SEC,
        ).response

        return self._check_ok_status(response) if self.validate else response
