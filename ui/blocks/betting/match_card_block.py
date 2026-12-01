from qa_core_ui.ui.base.block import BaseBlock
from qa_core_ui.ui.elements.html_element import HtmlElement


class MatchCardBlock(BaseBlock):
    _odds_button_xpath = (
        "//button[contains(@class, 'oddsButton')]"
        "[.//span[@class='oddsButtonLabel' and normalize-space(.)='{}']]"
    )

    def get_odds_button(self, label: str) -> HtmlElement:
        """Odds button by its label: "1" (home), "X" (draw) or "2" (away)"""
        return self._find_html_element(self._odds_button_xpath.format(label))

    def select_odds(self, label: str):
        self.get_odds_button(label).click()
