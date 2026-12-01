from qa_core.helpers.common.wait_time import LONG_TIMEOUT, SHORT_TIMEOUT
from qa_core.users import UserCredentials
from qa_core_ui.ui.base.page import BasePage
from ui.blocks.betting.bet_receipt_modal_block import BetReceiptModalBlock
from ui.blocks.betting.bet_slip_block import BetSlipBlock
from ui.blocks.betting.header_block import HeaderBlock
from ui.blocks.betting.match_card_block import MatchCardBlock


class MainPage(BasePage):
    _header_block_xpath = "//header[@id='app-header']"
    _match_list_xpath = "//*[@id='match-list']"
    _match_card_block_xpath = "//div[@id='match-card-{}']"
    _bet_slip_block_xpath = "//*[@id='bet-slip']"
    _bet_receipt_modal_block_xpath = "//*[@id='modal-success']"
    _bet_result_modal_xpath = "//*[@id='modal-success'] | //*[@id='modal-error']"

    @property
    def path(self) -> str:
        return "/"

    def open_as_user(self, user: UserCredentials):
        """The user context is passed to the web app as "user-id" query parameter"""
        self.open_url(f"{self.url}?user-id={user.user_id}")
        self._find_html_element(self._match_list_xpath, highlight=False)

    @property
    def header(self) -> HeaderBlock:
        return self._find_html_element(
            self._header_block_xpath, element_class=HeaderBlock
        )

    @property
    def bet_slip(self) -> BetSlipBlock:
        return self._find_html_element(
            self._bet_slip_block_xpath, element_class=BetSlipBlock
        )

    @property
    def bet_receipt_modal(self) -> BetReceiptModalBlock:
        return self._find_html_element(
            self._bet_receipt_modal_block_xpath, element_class=BetReceiptModalBlock
        )

    def get_match_card(self, match_id: str) -> MatchCardBlock:
        return self._find_html_element(
            self._match_card_block_xpath.format(match_id), element_class=MatchCardBlock
        )

    def wait_for_bet_result(self, timeout: int = LONG_TIMEOUT):
        """Wait until the placement resolves to the success receipt or the error modal"""
        self._find_html_element(self._bet_result_modal_xpath, timeout, highlight=False)

    def is_bet_receipt_modal_displayed(self) -> bool:
        return self._is_html_element_displayed(
            self._bet_receipt_modal_block_xpath, timeout=SHORT_TIMEOUT
        )
