from typing import Union

from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

from qa_core_ui.constants.timeouts import DEFAULT_TIMEOUT


class CustomWait:
    """Explicit waits for elements located by XPATH.

    Required for Selenium: unlike Playwright, Selenium does not auto-wait for elements,
    so every element lookup of the framework goes through these waits.
    """

    _poll_frequency = 0.5  # seconds

    def __init__(self, driver: WebDriver):
        self.driver = driver

    def _wait(self, timeout: int) -> WebDriverWait:
        return WebDriverWait(
            self.driver,
            timeout,
            poll_frequency=self._poll_frequency,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        )

    def find_element(
        self,
        xpath: str,
        timeout: int = DEFAULT_TIMEOUT,
        visible: bool = True,
    ) -> WebElement:
        """Get element after waiting for it to be present (and visible if required) and enabled"""

        def element_is_ready(driver: WebDriver) -> Union[WebElement, bool]:
            element = driver.find_element(By.XPATH, xpath)
            is_ready = (element.is_displayed() or not visible) and element.is_enabled()
            return element if is_ready else False

        try:
            return self._wait(timeout).until(element_is_ready)
        except TimeoutException as e:
            state = "displayed" if visible else "found in DOM"
            raise NoSuchElementException(
                f"Element is not {state} after {timeout} seconds. Locator:\n{xpath}"
            ) from e

    def wait_until_visible(self, xpath: str, timeout: int = DEFAULT_TIMEOUT):
        """Wait until an element or a first element from elements list is visible"""
        self.find_element(xpath, timeout, visible=True)

    def wait_for_text(self, xpath: str, text: str, timeout: int = DEFAULT_TIMEOUT):
        """Wait until the text of an element (trimmed) equals the text.
        Raises AssertionError on timeout, so it works as a soft check in @check.check_func steps.
        """

        def text_is_equal(driver: WebDriver) -> bool:
            return driver.find_element(By.XPATH, xpath).text.strip() == text

        try:
            self._wait(timeout).until(text_is_equal)
        except TimeoutException as e:
            try:
                actual_text = self.driver.find_element(By.XPATH, xpath).text.strip()
            except (NoSuchElementException, StaleElementReferenceException) as error:
                raise AssertionError(
                    f"Element is not found after {timeout} seconds. Locator:\n{xpath}"
                ) from error
            raise AssertionError(
                f"Element text '{actual_text}' is not equal to '{text}' "
                f"after {timeout} seconds. Locator:\n{xpath}"
            ) from e
