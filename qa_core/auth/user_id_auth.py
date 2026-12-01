from requests import PreparedRequest
from requests.auth import AuthBase

from qa_core.users import UserCredentials


class UserIdAuth(AuthBase):
    """Adds the user context header ("x-user-id") to every API request"""

    def __init__(self, credentials: UserCredentials):
        self.credentials = credentials

    def __call__(self, request: PreparedRequest) -> PreparedRequest:
        request.headers["x-user-id"] = self.credentials.user_id
        return request
