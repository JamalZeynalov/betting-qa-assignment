from qa_core.reporting.allure_annotations import decor_given
from qa_core.users import UserCredentials
from ui.applications.betting import Betting


@decor_given("{1} is logged in to {0}")
def given_user_is_logged_in_to_app(app: Betting, user: UserCredentials):
    """Open the main page in the context of the user and wait for the match list.

    Args:
        app: Betting application.
        user: User whose id is passed to the web app.
    """
    app.main_page.open_as_user(user)
