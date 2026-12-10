
import allure
from playwright.sync_api import expect
from pages.fpo_login_page import LoginPage
from test_data.fpo_test_data import FPO_INVALID_OTP, FPO_MOBILE_NUMBER


@allure.epic("Wadhwani Liftoff")
@allure.feature("Login")
@allure.story("Login page validation")
@allure.title("Verify login page loads successfully")
@allure.severity(allure.severity_level.CRITICAL)
def test_login_page_loads(app_page):

    with allure.step("Verify mobile number field is visible"):
        expect(app_page.get_by_role(
            "textbox",
            name="Mobile number"
        )).to_be_visible()

    with allure.step("Verify login page loaded successfully"):
        print("Login page loaded successfully")


@allure.epic("Wadhwani Liftoff")
@allure.feature("Login")
@allure.story("OTP validation")
@allure.title("Verify login rejects an invalid OTP")
@allure.severity(allure.severity_level.CRITICAL)
def test_login_rejects_invalid_otp(app_page):
    login = LoginPage(app_page)
    login.enter_phone_number(FPO_MOBILE_NUMBER)
    login.click_terms_checkbox()
    login.click_send_otp()
    login.enter_otp(FPO_INVALID_OTP)
    login.click_verify_otp()

    expect(app_page.get_by_role("alert")).to_have_text(
        "Invalid OTP. Please try again",
        timeout=10000
    )
