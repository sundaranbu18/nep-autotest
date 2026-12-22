from playwright.sync_api import Page, expect
from pytest_bdd import parsers, scenarios, then, when

from pages.common.app_shell import AppShell

scenarios("fpo_user/profile/my_profile.feature")


@when("I wait for my profile details to load")
def profile_loaded(page: Page):
    # The form renders empty and is filled once the profile API answers;
    # saving before that fails validation ("First name is required").
    for placeholder in ("Enter first name", "Enter last name", "Enter mobile number"):
        expect(page.get_by_placeholder(placeholder)).not_to_have_value("", timeout=30_000)


@when("I open My Profile from the avatar menu")
def open_my_profile(page: Page):
    AppShell(page).open_my_profile()


@then(parsers.parse('the profile fields "{selectors}" should be read-only'))
def readonly_fields(page: Page, selectors: str):
    for selector in [s.strip() for s in selectors.split(",")]:
        field = page.locator(selector)
        expect(field).to_be_visible()
        expect(field).to_have_attribute("readonly", "")


@then("the profile phone field should be read-only")
def phone_readonly(page: Page):
    expect(page.get_by_placeholder("Enter mobile number")).to_have_attribute("readonly", "")


@then("the profile language selector should be shown")
def language_selector(page: Page):
    expect(page.locator("#language-dropdown button").first).to_be_visible()


@when("I click the profile back arrow")
def back_arrow(page: Page):
    page.locator(".back-button").first.click()
