from qa_core.api.applications import BettingAPI
from qa_core.api_models.betting.balance import BalanceResponse
from qa_core.api_models.common import to_model
from qa_core.helpers.ui.string_converters import format_money
from qa_core.reporting.allure_annotations import decor_given, empty_step


@decor_given("User current balance is retrieved")
def given_user_current_balance(api: BettingAPI) -> BalanceResponse:
    """Get the balance of the authenticated user before the test actions.

    Args:
        api: Betting API client with an authenticated user.

    Returns:
        Current balance of the user.
    """
    balance = to_model(BalanceResponse, api.safe.balance.get_balance())
    empty_step(f"Current balance: {format_money(balance.balance)}")

    return balance
