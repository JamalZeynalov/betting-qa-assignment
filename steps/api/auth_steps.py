from qa_core.api.applications import BettingAPI
from qa_core.reporting.allure_annotations import decor_given
from qa_core.users import UserCredentials


@decor_given("{1} is authenticated for Betting API")
def given_user_is_authenticated_for_betting_api(api: BettingAPI, user: UserCredentials):
    """Send further requests in the context of the user.

    Args:
        api: Betting API client.
        user: User credentials.
    """
    api.authenticate_user(user)
