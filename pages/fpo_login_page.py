
from playwright.sync_api import expect
from utils.helpers import highlight_element, highlighted_element
from locators.fpo_login_locators import LoginLocators



class LoginPage:
    """Page Object Model for Login."""

    def __init__(self, page):
        self.page = page

    def goto(self, url):
        self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )


    def enter_phone_number(self, phone_number):
        field = self.page.locator(
            LoginLocators.PHONE_NUMBER_FIELD
        )
        field.wait_for(state="visible")
        highlight_element(field)
        field.fill(phone_number)



    def click_terms_checkbox(self):
        checkbox = self.page.locator(LoginLocators.CHECKBOX)
        checkbox.wait_for(state="visible")
        highlight_element(checkbox)
        checkbox.click()



    def click_send_otp(self):
        button = self.page.locator(
            LoginLocators.SEND_OTP_BUTTON
        )
        button.wait_for(state="visible")
        expect(button).to_be_enabled(timeout=35000)
        highlight_element(button)
        button.wait_for(state="attached")
        button.click()

    def close_otp_dialog(self):
        dialog = self.page.get_by_role("dialog")
        dialog.wait_for(state="visible")
        close_button = dialog.get_by_role("button", name="Close")
        highlight_element(close_button)
        close_button.click()
        dialog.wait_for(state="hidden")



    def enter_otp(self, otp):
        field = self.page.locator(
            LoginLocators.OTP_FIELD
        )
        field.wait_for(state="visible")
        highlight_element(field)
        field.fill(otp)



    def click_verify_otp(self):
        button = self.page.locator(
            LoginLocators.VERIFY_OTP_BUTTON
        )
        button.wait_for(state="visible")

        highlight_element(button)

        button.click()



    def is_login_successful(self):
        profile_icon = self.page.locator(
            LoginLocators.PROFILE_ICON
        )
        profile_icon.wait_for(state="visible", timeout=15000)
        with highlighted_element(profile_icon):
            return profile_icon.is_visible()
