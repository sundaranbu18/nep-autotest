"""Login (/login): phone number + terms -> Send OTP -> OTP dialog -> verify."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, expect

from core.base_page import BasePage
from locators.common.login_locators import LoginLocators as L


class LoginPage(BasePage):
    PATH = "/login"

    # ----- elements -------------------------------------------------------
    @property
    def phone_field(self) -> Locator:
        return self.page.locator(L.PHONE_NUMBER_FIELD)

    @property
    def terms_checkbox(self) -> Locator:
        return self.page.locator(L.TERMS_CHECKBOX).first

    @property
    def send_otp_button(self) -> Locator:
        return self.page.get_by_role("button", name=L.SEND_OTP_BUTTON)

    @property
    def otp_dialog(self) -> Locator:
        return self.page.get_by_role("dialog")

    @property
    def otp_field(self) -> Locator:
        return self.page.locator(L.OTP_FIELD)

    @property
    def verify_button(self) -> Locator:
        return self.page.get_by_role("button", name=re.compile(L.VERIFY_OTP_BUTTON, re.I))

    @property
    def profile_icon(self) -> Locator:
        return self.page.locator(L.PROFILE_ICON)

    @property
    def error_alert(self) -> Locator:
        return self.page.get_by_role("alert")

    # ----- actions --------------------------------------------------------
    def expect_loaded(self) -> None:
        self.expect_path()
        self.expect_visible(self.phone_field)

    def enter_phone_number(self, phone: str) -> None:
        self.fill(self.phone_field, phone)

    def accept_terms(self) -> None:
        if self.terms_checkbox.get_attribute("aria-checked") != "true":
            self.click(self.terms_checkbox)
        expect(self.terms_checkbox).to_have_attribute("aria-checked", "true")

    # Backwards-compatible alias used by older steps.
    click_terms_checkbox = accept_terms

    def click_send_otp(self) -> None:
        expect(self.send_otp_button).to_be_enabled(timeout=35_000)
        self.click(self.send_otp_button)

    def request_otp(self, phone: str) -> None:
        self.enter_phone_number(phone)
        self.accept_terms()
        self.click_send_otp()
        self.expect_visible(self.otp_field)

    def enter_otp(self, otp: str) -> None:
        self.fill(self.otp_field, otp)

    def click_verify_otp(self) -> None:
        self.click(self.verify_button)

    def close_otp_dialog(self) -> None:
        self.click(self.otp_dialog.get_by_role("button", name="Close"))
        expect(self.otp_dialog).to_be_hidden()

    def login(self, phone: str, otp: str) -> None:
        self.request_otp(phone)
        self.enter_otp(otp)
        self.click_verify_otp()

    # ----- assertions -----------------------------------------------------
    def expect_logged_in(self) -> None:
        """Signed in = left /login and the profile menu trigger is rendered."""
        expect(self.page).not_to_have_url(
            re.compile(r"/(login|verify)/?$"), timeout=self.settings.navigation_timeout_ms
        )
        self.expect_visible(self.profile_icon, timeout=self.settings.navigation_timeout_ms)

    def expect_invalid_otp_error(self) -> None:
        expect(self.error_alert.filter(has_text=L.INVALID_OTP_MESSAGE)).to_be_visible()

    def is_login_successful(self) -> bool:
        self.expect_logged_in()
        return True
