from selenium.webdriver.remote.webelement import WebElement

from qa_core.helpers.common.wait_time import SHORT_TIMEOUT
from qa_core_ui.utils.webdriver.custom_wait import CustomWait


class HtmlElement(WebElement):
    """Extending the Selenium WebElement object.
    Every simple web element (such as TextField) must inherit from this class.
    """

    def __init__(self, element: WebElement):
        super().__init__(element.parent, element.id)
        self._wait = CustomWait(element.parent)
        self._full_xpath: str = ""

    def highlight(self):
        """Adding red highlighting to found element on the web-page"""
        self.parent.execute_script(
            "arguments[0].setAttribute(arguments[1], arguments[2])",
            self,
            "style",
            "border: 2px solid red; border-style: dashed;",
        )

    def wait_for_text(self, text: str, timeout: int = SHORT_TIMEOUT):
        """Wait until the element text (trimmed) equals the text (e.g. a value the app updates).
        Raises AssertionError with the actual text if it doesn't match within the timeout.
        The element is located again by its full XPATH, so a re-render doesn't break the wait.
        """
        self._wait.wait_for_text(self._full_xpath, text, timeout)
