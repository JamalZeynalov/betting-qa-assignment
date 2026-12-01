from abc import ABCMeta, abstractmethod

from selenium.webdriver.remote.webdriver import WebDriver

from qa_core.environment import Environment
from qa_core.helpers.ui.string_formatters import camelcase_name_to_words
from qa_core_ui.ui.base.page import BasePage


class BaseApp(metaclass=ABCMeta):
    """The base abstract class from which every application should inherit"""

    def __init__(self, driver: WebDriver, env: Environment):
        self.driver = driver
        self.env = env

    def __repr__(self):
        return camelcase_name_to_words(self.__class__.__name__)

    def __str__(self):
        return camelcase_name_to_words(self.__class__.__name__)

    @property
    @abstractmethod
    def base_url(self) -> str:
        raise NotImplementedError()

    @property
    @abstractmethod
    def home_page(self) -> BasePage:
        raise NotImplementedError()

    def refresh_browser(self):
        self.driver.refresh()
