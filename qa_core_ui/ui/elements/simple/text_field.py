from typing import Any

from qa_core_ui.ui.elements.html_element import HtmlElement


class TextField(HtmlElement):
    """Wrapper containing specific methods for text field/area elements"""

    def type_text(self, text: Any):
        """Clear the text field and input the text"""
        self.clear()
        self.send_keys(str(text))
