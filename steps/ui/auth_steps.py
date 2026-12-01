from qa_core.reporting.allure_annotations import decor_given
from qa_core.users import UserCredentials
from ui.applications.betting import Betting


@decor_given("'{1}' is authenticated to the Sports Betting platform")
def given_user_is_authenticated_to_betting_platform(
    app: Betting, user: UserCredentials
):
    """Open the main page in the context of the user and wait for the match list.

    Args:
        app: Betting application.
        user: User whose id is passed to the web app.
    """
    app.main_page.open_as_user(user)
