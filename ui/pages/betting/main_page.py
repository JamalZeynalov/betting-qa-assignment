from qa_core.helpers.common.wait_time import LONG_TIMEOUT, SHORT_TIMEOUT
from qa_core.users import UserCredentials
from qa_core_ui.ui.base.page import BasePage
from ui.blocks.betting.bet_receipt_modal_block import BetReceiptModalBlock
from ui.blocks.betting.bet_slip_block import BetSlipBlock
from ui.blocks.betting.header_block import HeaderBlock
from ui.blocks.betting.match_card_block import MatchCardBlock


class MainPage(BasePage):
    _bet_receipt_modal_locator = "//div[@id='modal-success']"

    @property
    def path(self) -> str:
        return "/"

    def open_as_user(self, user: UserCredentials):
        """The user context is passed to the web app as "user-id" query parameter"""
        self.open_url(f"{self.url}?user-id={user.user_id}")
        self._find_html_element("//div[@id='match-list']", highlight=False)

    @property
    def header(self) -> HeaderBlock:
        return self._find_html_element(
            "//header[@id='app-header']", element_class=HeaderBlock
        )

    @property
    def bet_slip(self) -> BetSlipBlock:
        return self._find_html_element(
            "//div[@id='bet-slip']", element_class=BetSlipBlock
        )

    @property
    def bet_receipt_modal(self) -> BetReceiptModalBlock:
        return self._find_html_element(
            self._bet_receipt_modal_locator, element_class=BetReceiptModalBlock
        )

    @property
    def first_upcoming_match_card(self) -> MatchCardBlock:
        return self._find_html_element(
            "//div[starts-with(@id, 'match-card-')]"
            "[.//span[@class='badge' and text()='UPCOMING']]",
            element_class=MatchCardBlock,
        )

    def wait_for_bet_result(self, timeout: int = LONG_TIMEOUT):
        """Wait until the placement resolves to the success receipt or the error modal"""
        self._find_html_element(
            f"{self._bet_receipt_modal_locator} | //div[@id='modal-error']",
            timeout,
            highlight=False,
        )

    def is_bet_receipt_modal_displayed(self) -> bool:
        return self._is_html_element_displayed(
            self._bet_receipt_modal_locator, timeout=SHORT_TIMEOUT
        )
