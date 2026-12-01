from typing import List, Union

from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

from qa_core.helpers.common.wait_time import DEFAULT_TIMEOUT, POLL_FREQUENCY

SearchRoot = Union[WebDriver, WebElement]


class CustomWait:
    """Explicit waits for elements located by XPATH.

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
        """Get element after waiting for it to be present (and visible if required)"""
        search_root = root if root is not None else self.driver

        def element_is_ready(_) -> Union[WebElement, bool]:
            element = search_root.find_element(By.XPATH, xpath)
            return element if (element.is_displayed() or not visible) else False

        try:
            return self._wait(timeout).until(element_is_ready)
        except TimeoutException as e:
            state = "displayed" if visible else "found in DOM"
            raise NoSuchElementException(
                f"Element is not {state} after {timeout} seconds. Locator:\n{xpath}"
            ) from e

    def find_elements(
        self,
        xpath: str,
        timeout: int = DEFAULT_TIMEOUT,
        visible: bool = True,
        root: SearchRoot = None,
    ) -> List[WebElement]:
        """Get all elements by XPATH after waiting for the first of them"""
        search_root = root if root is not None else self.driver
        self.find_element(xpath, timeout, visible=visible, root=search_root)

        return search_root.find_elements(By.XPATH, xpath)

    def wait_until_visible(self, xpath: str, timeout: int = DEFAULT_TIMEOUT):
        """Wait until an element or a first element from elements list is visible"""
        self.find_element(xpath, timeout, visible=True)

    def wait_for_element_not_visible(
        self, xpath: str, timeout: int = DEFAULT_TIMEOUT, verbose_name: str = "Element"
    ):
        """Wait until an element or a first element
        from elements list is not visible (or not existing)

        verbose_name:
            A human-readable name of the element (e.g. "Submit button")
        """
        try:
            self._wait(timeout).until(
                ec.invisibility_of_element_located((By.XPATH, xpath))
            )
        except TimeoutException as e:
            raise TimeoutError(
                f"{verbose_name} is still visible after {timeout} seconds. Locator:\n{xpath}"
            ) from e
