from qa_core_ui.ui.base.block import BaseBlock
from qa_core_ui.ui.elements.html_element import HtmlElement


class HeaderBlock(BaseBlock):
    @property
    def balance(self) -> HtmlElement:
        return self._find_html_element(
            "//div[@id='header-balance']/span[not(contains(@class, 'icon'))]"
        )
