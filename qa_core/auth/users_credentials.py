from qa_core.environment_variables_setup import USER_ID
from qa_core.users import UserCredentials


def get_default_user() -> UserCredentials:
    """Candidate user from .env (has its own balance)"""
    assert USER_ID, "USER_ID is not set. Copy .env.template to .env and fill it in"

    return UserCredentials(verbose_name="Default User", user_id=USER_ID)
