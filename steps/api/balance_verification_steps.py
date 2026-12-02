import pytest_check as check
from hamcrest import assert_that, equal_to

from qa_core.api_models.betting.balance import BalanceResponse
from qa_core.reporting.allure_annotations import decor_then


@check.check_func
@decor_then("User balance is unchanged")
def then_user_balance_is_unchanged(
    actual_balance: BalanceResponse, initial_balance: BalanceResponse
):
    assert_that(
        actual_balance,
        equal_to(initial_balance),
        f"User balance changed: expected {initial_balance}, actual {actual_balance}",
    )
