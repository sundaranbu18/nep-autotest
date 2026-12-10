"""Login and session steps."""

import re

from playwright.sync_api import Page, expect
from pytest_bdd import given, parsers, then, when

from config.settings import SETTINGS
from core.auth import AuthManager
from pages.auth.login_page import LoginPage
from pages.components.app_shell import AppShell

RESEND_SECONDS = 25


@then("the mobile number field should be shown")
def phone_shown(page: Page):
    LoginPage(page).expect_loaded()


@then(parsers.parse('the country code should default to "{code}"'))
def country_code(page: Page, code: str):
    expect(page.get_by_role("button", name="Toggle country code dropdown")).to_contain_text(code)


@when(parsers.parse('I enter "{number}" as the mobile number'))
def enter_phone(page: Page, number: str):
    LoginPage(page).enter_phone_number(number)


@when(parsers.parse('I type "{text}" as the mobile number'))
def type_phone(page: Page, text: str):
    field = LoginPage(page).phone_field
    field.click()
    field.press_sequentially(text)


@then(parsers.parse('the mobile number field should contain "{value}"'))
def phone_value(page: Page, value: str):
    expect(LoginPage(page).phone_field).to_have_value(value)


@then(parsers.parse('the mobile number field should contain the "{persona}" persona\'s number'))
def phone_value_persona(page: Page, persona: str):
    expect(LoginPage(page).phone_field).to_have_value(SETTINGS.persona(persona).phone)


@when("I accept the terms")
def toggle_terms(page: Page):
    # Toggles: a second call un-ticks (AUTH_002 relies on that).
    login = LoginPage(page)
    login.click(login.terms_checkbox)


@then(parsers.parse('the mobile number error should read "{message}"'))
def phone_error(page: Page, message: str):
    expect(page.locator("#login-phone-error")).to_have_text(message)
    expect(LoginPage(page).phone_field).to_have_attribute("aria-invalid", "true")


@when("I open the country code list")
def open_country_list(page: Page):
    page.get_by_role("button", name="Toggle country code dropdown").click()


@then(parsers.parse('the country codes "{codes}" should be offered'))
def country_codes(page: Page, codes: str):
    for entry in [c.strip() for c in codes.split(",")]:
        name, _, dial = entry.rpartition(" ")
        option = page.locator("li").filter(has_text=name).filter(has_text=dial)
        expect(option.first).to_be_visible()


@when(parsers.parse('I search the country code list for "{text}"'))
def search_country(page: Page, text: str):
    page.get_by_placeholder("Search...").fill(text)


@when(parsers.parse('I pick the country code "{code}"'))
def pick_country(page: Page, code: str):
    name, _, dial = code.rpartition(" ")
    page.locator("li").filter(has_text=name).filter(has_text=dial).first.click()


@then(parsers.parse('the "{text}" link should point to "{href}"'))
def link_href(page: Page, text: str, href: str):
    link = page.get_by_role("link", name=text).first
    expect(link).to_have_attribute("href", href)
    expect(link).to_have_attribute("target", "_blank")


@when(parsers.parse('I request an OTP for the "{persona}" persona'))
def request_otp(page: Page, persona: str):
    data = AuthManager.require(persona)
    LoginPage(page).request_otp(data.phone)


@then(parsers.parse('the OTP dialog should mention the "{persona}" persona\'s number'))
def otp_mentions(page: Page, persona: str):
    expect(LoginPage(page).otp_dialog).to_contain_text(SETTINGS.persona(persona).phone)


@when(parsers.parse('I enter "{otp}" as the OTP'))
def enter_otp(page: Page, otp: str):
    LoginPage(page).enter_otp(otp)


@when("I enter the invalid OTP")
def enter_invalid(page: Page):
    LoginPage(page).enter_otp(SETTINGS.invalid_otp)


@when(parsers.parse('I enter the "{persona}" persona\'s OTP'))
def enter_persona_otp(page: Page, persona: str):
    LoginPage(page).enter_otp(SETTINGS.persona(persona).otp)


@then(parsers.parse('the OTP error should read "{message}"'))
def otp_error(page: Page, message: str):
    expect(page.locator("#login-otp-error")).to_have_text(message)


@when("I close the OTP dialog")
def close_otp(page: Page):
    LoginPage(page).close_otp_dialog()


@when("I wait for the OTP resend countdown to finish")
def wait_resend(page: Page):
    # A real wait: the countdown runs on the page timer started with the dialog.
    expect(page.get_by_role("button", name="Resend OTP")).to_be_visible(
        timeout=(RESEND_SECONDS + 10) * 1000
    )


@then("I should be signed in")
def signed_in(page: Page):
    LoginPage(page).expect_logged_in()


# ----- session ---------------------------------------------------------------
@given(parsers.parse('I am freshly logged in as the "{persona}" persona'), target_fixture="page")
def fresh_login(page: Page, persona: str) -> Page:
    """UI login in a brand-new context, so logging out never spoils the
    cached session other tests reuse."""
    data = AuthManager.require(persona)
    login = LoginPage(page)
    login.open()
    login.login(data.phone, data.otp)
    login.expect_logged_in()
    return page


@when("I log out")
def log_out(page: Page):
    AppShell(page).logout()
    expect(page).to_have_url(re.compile(r"/login/?$"), timeout=SETTINGS.navigation_timeout_ms)


@then("the stored access token should be cleared")
def token_cleared(page: Page):
    expect(page).to_have_url(re.compile(r"/login/?$"))
    token = page.evaluate("() => window.localStorage.getItem('@accessToken')")
    assert not token, "Access token still present after logout"


@when(parsers.parse('I enter "{number}" in the accelerate phone field'))
def accelerate_phone(page: Page, number: str):
    page.get_by_placeholder("Enter your phone number").fill(number)
