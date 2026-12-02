from qa_core_ui.ui.base.block import BaseBlock
from qa_core_ui.ui.elements.html_element import HtmlElement


class MatchCardBlock(BaseBlock):
    _odds_button_locator = "//button[span[@class='oddsButtonLabel' and text()='{}']]"

    @property
    def home_team(self) -> HtmlElement:
        return self._find_html_element(
            "//div[@class='teamRow'][1]/span[@class='teamName']"
        )

    @property
    def away_team(self) -> HtmlElement:
        return self._find_html_element(
            "//div[@class='teamRow'][2]/span[@class='teamName']"
        )

    def get_odds_button(self, label: str) -> HtmlElement:
        """Odds button by its label: "1" (home), "X" (draw) or "2" (away)"""
        return self._find_html_element(self._odds_button_locator.format(label))

    def get_odds_value(self, label: str) -> HtmlElement:
        """Odds value shown on the button with the label"""
        return self._find_html_element(
            self._odds_button_locator.format(label) + "/span[@class='oddsButtonValue']"
        )
