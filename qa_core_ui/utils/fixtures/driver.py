from typing import Callable, Generator

import allure
import pytest
from pytest_check import check
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.remote.webdriver import WebDriver

from qa_core.environment_variables_setup import HEADLESS


def _attach_screenshot_on_soft_failure(driver: WebDriver) -> Callable[[str], None]:
    """Callback for pytest-check: attach a screenshot to Allure on every failed soft check"""

    def attach_screenshot(message: str):
        allure.attach(
            driver.get_screenshot_as_png(),
            name=message.splitlines()[0][:100],
            attachment_type=allure.attachment_type.PNG,
        )

    return attach_screenshot


def get_driver() -> WebDriver:
    """Start local Chrome. The matching chromedriver is resolved by Selenium Manager"""
    options = ChromeOptions()
    options.add_argument("--window-size=1440,900")
    if HEADLESS:
        options.add_argument("--headless=new")

    return webdriver.Chrome(options=options)


@pytest.fixture
def driver() -> Generator[WebDriver, None, None]:
    local_driver = get_driver()
    check.call_on_fail(_attach_screenshot_on_soft_failure(local_driver))

    yield local_driver
    check.call_on_fail(None)
    local_driver.quit()
