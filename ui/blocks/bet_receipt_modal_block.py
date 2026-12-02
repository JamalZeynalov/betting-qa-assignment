from qa_core_ui.ui.base.block import BaseBlock
from qa_core_ui.ui.elements.html_element import HtmlElement


class BetReceiptModalBlock(BaseBlock):
    @property
    def title(self) -> HtmlElement:
        return self._find_html_element("//h2[@class='modalTitle']")

    @property
    def bet_id(self) -> HtmlElement:
        return self._find_html_element("//span[@id='modal-success-bet-id']")

    @property
    def match(self) -> HtmlElement:
        return self._find_html_element("//div[@id='modal-success-match']")

    @property
    def stake(self) -> HtmlElement:
        return self._find_html_element("//div[@id='modal-success-stake']")

    @property
    def odds(self) -> HtmlElement:
        return self._find_html_element("//div[@id='modal-success-odds']")

    @property
    def payout(self) -> HtmlElement:
        return self._find_html_element("//span[@id='modal-success-payout']")

    @property
    def placed_at(self) -> HtmlElement:
        return self._find_html_element("//div[@id='modal-success-placed-at']")
