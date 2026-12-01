import pytest

from qa_core.auth.users_credentials import get_default_user
from qa_core.users import UserCredentials


@pytest.fixture(scope="session")
def default_user() -> UserCredentials:
    return get_default_user()
