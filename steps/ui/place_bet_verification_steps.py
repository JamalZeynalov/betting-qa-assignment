from typing import Union

import pytest_check as check
from hamcrest import assert_that

from qa_core.api.applications import BettingAPI
from qa_core.api_models.betting.balance import BalanceResponse
from qa_core.api_models.betting.matches import MatchResponse
from qa_core.api_models.common import to_model
from qa_core.helpers.ui.string_converters import format_money
from qa_core.reporting.allure_annotations import decor_then
from ui.applications.betting import Betting
from utils.constants.betting import SELECTION_NAMES, Selection

# pylint: disable=too-many-arguments


@decor_then("Bet is placed successfully and the receipt matches the bet slip")
def then_bet_is_placed_successfully(
    app: Betting,
    api: BettingAPI,
    match: MatchResponse,
    selection: Selection,
    stake: Union[int, float],
    initial_balance: BalanceResponse,
):
    """Fail-fast on the receipt, then soft checks of every receipt value and the balance.

    Args:
        app: Betting application (the receipt is open).
        api: Authenticated Betting API client (to compare the UI with the backend).
        match: Match the bet was placed on.
        selection: Selected outcome.
        stake: Entered stake.
        initial_balance: Balance before the bet.
    """
    assert_that(
        app.main_page.is_bet_receipt_modal_displayed(), "Bet receipt is not displayed"
    )
    receipt = app.main_page.bet_receipt_modal
    odds = {
        Selection.HOME: match.odds.home,
        Selection.DRAW: match.odds.draw,
        Selection.AWAY: match.odds.away,
    }[selection]
    expected_balance = round(initial_balance.balance - stake, 2)

    check.equal(receipt.get_title(), "Bet Placed Successfully!", "Receipt title")
    check.is_true(receipt.get_bet_id().startswith("#B-"), "Receipt has no Bet ID")
    check.equal(
        receipt.get_match(),
        f"{match.homeTeam} vs {match.awayTeam}",
        "Receipt match (home team first)",
    )
    check.is_in(
        SELECTION_NAMES[selection], receipt.text, "Receipt does not show the selection"
    )
    check.equal(receipt.get_stake(), format_money(stake), "Receipt stake")
    check.equal(receipt.get_odds(), f"{odds:.2f}", "Receipt odds")
    check.equal(
        receipt.get_payout(),
        format_money(stake * odds),
        "Receipt potential payout (stake x odds)",
    )
    check.is_true(receipt.get_placed_at(), "Receipt has no placement timestamp")

    api_balance = to_model(BalanceResponse, api.safe.balance.get_balance()).balance
    check.equal(api_balance, expected_balance, "Backend balance after the bet")
    check.equal(
        app.main_page.header.get_balance(),
        expected_balance,
        "Header balance after the bet",
    )
