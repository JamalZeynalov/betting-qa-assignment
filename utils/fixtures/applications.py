import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from qa_core.environment import Environment
from ui.applications.betting import Betting


@pytest.fixture
def betting_app(driver: WebDriver, env: Environment) -> Betting:
    return Betting(driver, env)
