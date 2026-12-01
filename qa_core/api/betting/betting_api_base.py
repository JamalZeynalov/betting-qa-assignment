from requests.auth import AuthBase

from qa_core.api.base.base_microservice_methods import BaseMicroserviceApiMethods
from qa_core.api.resources import BETTING_API_RESOURCES
from qa_core.environment import Environment


class BettingApiBase(BaseMicroserviceApiMethods):
    """Requests to Betting API"""

    def __init__(self, env: Environment, auth: AuthBase, validate: bool):
        self.resources = BETTING_API_RESOURCES
        super().__init__(env, auth, self.resources, validate)

    @property
    def api_url(self) -> str:
        return self.env.api_url
