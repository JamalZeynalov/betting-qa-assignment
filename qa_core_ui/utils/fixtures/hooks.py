import allure
import pytest
from loguru import logger
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.remote.webdriver import WebDriver


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # pylint: disable=unused-argument
    """Add attachments to Allure report for unsuccessful UI test"""

    # Add test layer label to all tests
    is_ui_test = "driver" in item.fixturenames
    item.own_markers.append(allure.label("layer", "UI" if is_ui_test else "API"))
    outcome = yield

    # Add attachments to all unsuccessful UI tests
    rep = outcome.get_result()
    browser: WebDriver = getattr(item, "funcargs", {}).get("driver")

    if rep.outcome == "failed" and browser:
        try:
            allure.attach(
                name="screenshot",
                body=browser.get_screenshot_as_png(),
                attachment_type=allure.attachment_type.PNG,
            )
            allure.attach(
                name="current_html_page",
                body=browser.page_source,
                attachment_type=allure.attachment_type.HTML,
            )
            allure.attach(
                name="current_url",
                body=browser.current_url,
                attachment_type=allure.attachment_type.TEXT,
            )
        except WebDriverException as error:
            logger.warning(f"Failed to attach browser state to Allure: {error}")
