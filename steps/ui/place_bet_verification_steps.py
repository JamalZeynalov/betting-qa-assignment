import re
from datetime import datetime, timedelta
from typing import List, Union

import pytest_check as check
from hamcrest import assert_that, equal_to

from qa_core.api_models.betting.balance import BalanceResponse
from qa_core.api_models.betting.matches import MatchResponse
from qa_core.helpers.ui.string_converters import format_money, money_to_float
from qa_core.reporting.allure_annotations import decor_then
from ui.applications.betting import Betting


def _get_recent_placement_labels(minutes: int) -> List[str]:
    """Receipt placement labels ("today, 09:03 pm") for now and the last minutes"""
    now = datetime.now()
    return [
        f"today, {now - timedelta(minutes=minute):%I:%M %p}".lower()
        for minute in range(minutes + 1)
    ]


@decor_then("Bet receipt matches the placed bet")
def then_bet_receipt_matches_placed_bet(
    app: Betting,
    match: MatchResponse,
    stake: Union[int, float],
    odds: float,
):
    assert_that(
        app.main_page.is_bet_receipt_modal_displayed(), "Bet receipt is not displayed"
    )

    receipt = app.main_page.bet_receipt_modal
    check.equal(receipt.title.text, "Bet Placed Successfully!", "Bet receipt title")
    bet_id = receipt.bet_id.text
    check.is_true(
        re.fullmatch(r"#B-\d{5}", bet_id),
        f"Bet receipt Bet ID '{bet_id}' doesn't match '#B-<5 digits>'",
    )
    check.equal(
        receipt.match.text, f"{match.homeTeam} vs {match.awayTeam}", "Bet receipt match"
    )
    check.equal(receipt.stake.text, format_money(stake), "Bet receipt stake")
    check.equal(receipt.odds.text, f"{odds:.2f}", "Bet receipt odds")
    check.equal(
        receipt.payout.text,
        format_money(stake * odds),
        "Bet receipt potential payout (stake x odds)",
    )
    check.is_in(
        receipt.placed_at.text.lower(),
        _get_recent_placement_labels(2),
        "Bet receipt placement time",
    )


@check.check_func
@decor_then("Header balance is reduced by stake '{2}'")
def then_header_balance_is_reduced_by_stake(
    app: Betting, initial_balance: BalanceResponse, stake: Union[int, float]
):
    expected_balance = round(initial_balance.balance - stake, 2)
    actual_balance = money_to_float(app.main_page.header.balance.text)
    assert_that(
        actual_balance,
        equal_to(expected_balance),
        f"Header balance {actual_balance} doesn't match expected {expected_balance}",
    )
