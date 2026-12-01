from abc import ABCMeta, abstractmethod
from typing import Type, TypeVar

from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.remote.webdriver import WebDriver

from qa_core.helpers.common.wait_time import DEFAULT_TIMEOUT, SHORT_TIMEOUT
from qa_core.helpers.ui.string_formatters import camelcase_name_to_words
from qa_core_ui.ui.elements.html_element import HtmlElement
from qa_core_ui.utils.webdriver.custom_wait import CustomWait

# pylint: disable=too-many-arguments

ElementType = TypeVar("ElementType", bound=HtmlElement)


class BasePage(metaclass=ABCMeta):
    """The base abstract class from which every Page Object must inherit"""

    def __init__(self, driver: WebDriver, base_url: str):
        self.__base_url = base_url
        self._driver = driver
        self._wait = CustomWait(self._driver)

    def __repr__(self):
        page_name = camelcase_name_to_words(self.__class__.__name__)
        return page_name

    @property
    @abstractmethod
    def path(self) -> str:
        raise NotImplementedError()

    @property
    def url(self) -> str:
        return f"{self.__base_url}{self.path}"

    @property
    def is_current_page(self) -> bool:
        return self.url == self._driver.current_url

    def open_url(self, url: str):
        self._driver.get(url)

    def open(self):
        self.open_url(self.url)
        assert self.is_current_page, (
            f"Current page is not '{self}' "
            f"but actual URL is '{self._driver.current_url}'"
        )

    def _find_html_element(
        self,
        xpath: str,
        timeout: int = DEFAULT_TIMEOUT,
        element_class: Type[ElementType] = HtmlElement,
        highlight: bool = True,
        visible: bool = True,
    ) -> ElementType:
        """Find element or block by XPATH and cast it to specified class

        :param xpath:
            Locator value (e.g. "//div[@id='bet-slip']")
        :param timeout:
            Time to wait until element is displayed
        :param element_class:
            Custom HtmlElement class (e.g. TextField, a block, etc.)
            to convert the found element to
        :param highlight:
            Set this to False if you need to avoid highlighting for this element
        :param visible:
            Defines if the element is expected to be visible
            Set it to False if you need to find 'input' element which is not visible

        :return: the found HtmlElement (or simple element) object
        """
        web_element = self._wait.find_element(xpath, timeout, visible=visible)

        # noinspection PyCallingNonCallable
        element = element_class(web_element)

        if highlight:
            element.highlight()

        element._full_xpath += xpath

        return element

    def _wait_element_to_disappear(
        self, xpath: str, timeout: int = DEFAULT_TIMEOUT, verbose_name: str = None
    ):
        self._wait.wait_for_element_not_visible(xpath, timeout, verbose_name)

    def _is_html_element_displayed(
        self,
        xpath: str,
        timeout: int = SHORT_TIMEOUT,
    ) -> bool:
        try:
            self._wait.wait_until_visible(xpath, timeout)
        except NoSuchElementException:
            return False

        return True

    def get_current_url(self) -> str:
        return self._driver.current_url
