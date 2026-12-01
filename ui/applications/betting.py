from selenium.webdriver.remote.webdriver import WebDriver

from qa_core.environment import Environment
from qa_core_ui.ui.base.app import BaseApp
from ui.pages.betting.main_page import MainPage


class Betting(BaseApp):
    def __init__(self, driver: WebDriver, env: Environment):
        super().__init__(driver, env)
        self.main_page = MainPage(driver, self.base_url)

    @property
    def base_url(self) -> str:
        return self.env.base_url

    @property
    def home_page(self) -> MainPage:
        return self.main_page
