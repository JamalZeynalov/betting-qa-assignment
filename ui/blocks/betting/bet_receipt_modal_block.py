from qa_core_ui.ui.base.block import BaseBlock


class BetReceiptModalBlock(BaseBlock):
    _title_xpath = "//h2[contains(@class, 'modalTitle')]"
    _bet_id_xpath = "//*[@id='modal-success-bet-id']"
    _match_xpath = "//*[@id='modal-success-match']"
    _stake_xpath = "//*[@id='modal-success-stake']"
    _odds_xpath = "//*[@id='modal-success-odds']"
    _payout_xpath = "//*[@id='modal-success-payout']"
    _placed_at_xpath = "//*[@id='modal-success-placed-at']"
    _close_button_xpath = "//button[@id='modal-success-close']"

    def get_title(self) -> str:
        return self._find_html_element(self._title_xpath).text

    def get_bet_id(self) -> str:
        return self._find_html_element(self._bet_id_xpath).text

    def get_match(self) -> str:
        return self._find_html_element(self._match_xpath).text

    def get_stake(self) -> str:
        return self._find_html_element(self._stake_xpath).text

    def get_odds(self) -> str:
        return self._find_html_element(self._odds_xpath).text

    def get_payout(self) -> str:
        return self._find_html_element(self._payout_xpath).text

    def get_placed_at(self) -> str:
        return self._find_html_element(self._placed_at_xpath).text

    def close(self):
        self._find_html_element(self._close_button_xpath).click()
