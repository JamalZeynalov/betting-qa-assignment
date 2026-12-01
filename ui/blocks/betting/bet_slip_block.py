from typing import Union

from qa_core.helpers.ui.string_converters import money_to_float
from qa_core_ui.ui.base.block import BaseBlock
from qa_core_ui.ui.elements.html_element import HtmlElement
from qa_core_ui.ui.elements.simple.text_field import TextField


class BetSlipBlock(BaseBlock):
    _stake_field_xpath = "//input[@id='bet-slip-stake-input']"
    _place_bet_button_xpath = "//button[@id='bet-slip-place-bet']"
    _potential_payout_xpath = "//*[@id='bet-slip-potential-payout']"

    @property
    def stake_field(self) -> TextField:
        return self._find_html_element(self._stake_field_xpath, element_class=TextField)

    @property
    def place_bet_button(self) -> HtmlElement:
        return self._find_html_element(self._place_bet_button_xpath)

    def enter_stake(self, stake: Union[int, float, str]):
        self.stake_field.type_text(stake)

    def place_bet(self):
        self.place_bet_button.click()

    def get_potential_payout(self) -> float:
        return money_to_float(
            self._find_html_element(self._potential_payout_xpath).text
        )
