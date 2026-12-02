from qa_core.api.applications import BettingAPI
from qa_core.api_models.betting.balance import BalanceResponse
from qa_core.api_models.common import to_model
from qa_core.reporting.allure_annotations import decor_when
from qa_core.reporting.allure_helpers import attach_json_to_allure


@decor_when("User gets the balance")
def when_user_gets_balance(api: BettingAPI) -> BalanceResponse:
    response = api.safe.balance.get_balance()
    attach_json_to_allure(response, "balance_response")

    return to_model(BalanceResponse, response)
