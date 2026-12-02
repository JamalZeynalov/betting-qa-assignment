from hamcrest import assert_that, is_
from requests import Response

from qa_core.reporting.allure_annotations import decor_then


@decor_then("Bet is not placed")
def then_bet_is_not_placed(response: Response):
    assert_that(
        response.ok,
        is_(False),
        f"Bet is placed: the API responded with {response.status_code}",
    )
