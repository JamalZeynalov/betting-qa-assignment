from abc import ABC, abstractmethod

from requests.auth import AuthBase

from qa_core.auth.user_id_auth import UserIdAuth
from qa_core.environment import Environment
from qa_core.users import UserCredentials


class BaseAPI(ABC):
    def __init__(self, env: Environment, auth: AuthBase = None):
        self._env = env
        self._auth = auth

    def __repr__(self):
        return f"{self.__class__.__name__}"

    @property
    @abstractmethod
    def safe(self):
        """Should be used to create positive business steps expected to be success"""

    @property
    @abstractmethod
    def raw(self):
        """Should be used for negative test cases (e.g. verifying expected errors)"""

    def check_is_authenticated(self):
        assert bool(self._auth), "Authentication header is not set!"

    def authenticate_user(self, credentials: UserCredentials):
        """All further requests will be sent in the context of the user"""
        self._auth = UserIdAuth(credentials)
