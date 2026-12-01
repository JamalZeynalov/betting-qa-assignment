from qa_core.helpers.ui.string_converters import money_to_float
from qa_core_ui.ui.base.block import BaseBlock


class HeaderBlock(BaseBlock):
    _balance_xpath = (
        "//*[@id='header-balance']//span[contains(normalize-space(.), 'Balance')]"
    )

    def get_balance(self) -> float:
        return money_to_float(self._find_html_element(self._balance_xpath).text)
