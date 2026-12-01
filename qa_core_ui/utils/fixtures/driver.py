import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.remote.webdriver import WebDriver

from qa_core.environment_variables_setup import HEADLESS

WINDOW_SIZE = "1440,900"


def get_driver() -> WebDriver:
    """Start local Chrome. The matching chromedriver is resolved by Selenium Manager"""
    options = ChromeOptions()
    options.add_argument(f"--window-size={WINDOW_SIZE}")
    if HEADLESS:
        options.add_argument("--headless=new")

    return webdriver.Chrome(options=options)


@pytest.fixture
def driver() -> WebDriver:
    local_driver = get_driver()

    yield local_driver
    local_driver.quit()
