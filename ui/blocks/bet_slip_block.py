from qa_core_ui.ui.base.block import BaseBlock
from qa_core_ui.ui.elements.html_element import HtmlElement
from qa_core_ui.ui.elements.simple.text_field import TextField


class BetSlipBlock(BaseBlock):
    @property
    def stake_field(self) -> TextField:
        return self._find_html_element(
            "//input[@id='bet-slip-stake-input']", element_class=TextField
        )

    @property
    def place_bet_button(self) -> HtmlElement:
        return self._find_html_element("//button[@id='bet-slip-place-bet']")
