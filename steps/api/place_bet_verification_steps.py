import pytest_check as check
from hamcrest import assert_that, equal_to
from requests import Response

from qa_core.api.applications import BettingAPI
from qa_core.api_models.betting.balance import BalanceResponse
from qa_core.api_models.betting.bets import ErrorResponse
from qa_core.api_models.common import to_model
from qa_core.reporting.allure_annotations import decor_then


@decor_then("Bet is rejected with '{1}' validation error")
def then_bet_is_rejected_with_validation_error(response: Response, expected_error: str):
    assert_that(
        response.status_code,
        equal_to(422),
        f"Bet is not rejected as a validation error. Response: {response.text}",
    )
    error = to_model(ErrorResponse, response.json())
    assert_that(error.error, equal_to(expected_error), f"Unexpected error: {error}")


@check.check_func
@decor_then("User balance is unchanged")
def then_user_balance_is_unchanged(api: BettingAPI, initial_balance: BalanceResponse):
    balance = to_model(BalanceResponse, api.safe.balance.get_balance())
    assert_that(
        balance.balance,
        equal_to(initial_balance.balance),
        "Balance has changed after a rejected bet",
    )
