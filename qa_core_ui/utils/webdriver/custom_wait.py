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

from qa_core.helpers.common.wait_time import DEFAULT_TIMEOUT, POLL_FREQUENCY

SearchRoot = Union[WebDriver, WebElement]


class CustomWait:
    """Explicit waits for elements located by XPATH.

    Required for Selenium: unlike Playwright, Selenium does not auto-wait for elements,
    so every element lookup of the framework goes through these waits.

    The search root is the whole page (driver) by default,
    or a parent WebElement for relative ("./...") locators.
    """

    def __init__(self, driver: WebDriver):
        self.driver = driver

    def _wait(self, timeout: int) -> WebDriverWait:
        return WebDriverWait(
            self.driver,
            timeout,
            poll_frequency=POLL_FREQUENCY,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        )

    def find_element(
        self,
        xpath: str,
        timeout: int = DEFAULT_TIMEOUT,
        visible: bool = True,
        root: SearchRoot = None,
    ) -> WebElement:
        """Get element after waiting for it to be present (and visible if required) and enabled"""
        search_root = root if root is not None else self.driver

        def element_is_ready(_) -> Union[WebElement, bool]:
            element = search_root.find_element(By.XPATH, xpath)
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
