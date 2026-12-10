
import pytest
import allure

from playwright.sync_api import Page
from utils.helpers import capture_screenshot
from pages.fpo_login_page import LoginPage
from test_data.fpo_test_data import FPO_MOBILE_NUMBER, FPO_VALID_OTP


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {
        **browser_type_launch_args,
        "args": ["--start-maximized"],
        "slow_mo": 1000
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "no_viewport": True
    }


@pytest.fixture(scope="session")
def base_url():
    return "https://dev.wadhwaniliftoff.ai/en/login"


@pytest.fixture
def app_page(page: Page, base_url: str):
    """
    Opens the application before each test.
    Playwright plugin manages browser lifecycle.
    """
    page.goto(base_url, wait_until="domcontentloaded")
    return page


@pytest.fixture
def fpo_logged_in_page(app_page):
    """
    Logs in as FPO user and returns the authenticated page.
    """

    login = LoginPage(app_page)

    # Enter FPO mobile number
    login.enter_phone_number(FPO_MOBILE_NUMBER)

    # Accept terms and conditions
    login.click_terms_checkbox()

    # Click Send OTP
    login.click_send_otp()

    # Enter OTP
    login.enter_otp(FPO_VALID_OTP)

    # Verify OTP
    login.click_verify_otp()

    # Verify successful login
    assert login.is_login_successful(), "FPO login failed"
    app_page.wait_for_url("**/en/home", timeout=15000)

    return app_page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Captures screenshot and attaches it to Allure
    when a test fails.
    """
    _ = call

    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:

        page = item.funcargs.get("app_page")

        if page:
            screenshot_path = capture_screenshot(
                page,
                item.name
            )

            allure.attach.file(
                str(screenshot_path),
                name="Failure Screenshot",
                attachment_type=allure.attachment_type.PNG
            )

            print(f"\nScreenshot saved: {screenshot_path}")

