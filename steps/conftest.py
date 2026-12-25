"""Generic Gherkin steps shared by every feature.

Feature-specific steps live next to their feature's test module. Keep steps
here generic (navigation, visibility, buttons, URL) so feature files read the
same everywhere. A step that logs in overrides the ``page`` fixture, so every
later step just asks for ``page``.
"""

from __future__ import annotations

import re

from playwright.sync_api import Page, expect
from pytest_bdd import given, parsers, then, when

from config.settings import SETTINGS
from core.viewports import MOBILE_VIEWPORT
from pages.common.chat_pages import ConversationSidebar
from pages.common.app_shell import AppShell


def _landing_for(persona: str) -> str:
    return "/service-providers" if persona == "institute" else "/home"


# ----- who is the user -------------------------------------------------------
@given("I am a signed-out visitor", target_fixture="page")
def signed_out_visitor(page: Page) -> Page:
    return page


@given(parsers.parse('I am logged in as the "{persona}" persona'), target_fixture="page")
def logged_in_as(login_as, persona: str, scenario_state: dict) -> Page:
    page = login_as(persona, landing=_landing_for(persona))
    scenario_state["page"] = page
    return page


@given(
    parsers.parse('I am logged in as the "{persona}" persona on a mobile screen'),
    target_fixture="page",
)
def logged_in_as_mobile(login_as, persona: str, scenario_state: dict) -> Page:
    page = login_as(
        persona,
        viewport=MOBILE_VIEWPORT,
        landing=_landing_for(persona),
    )
    scenario_state["page"] = page
    return page


# ----- navigation ------------------------------------------------------------
@given(parsers.parse('I open the "{path}" page'))
@when(parsers.parse('I open the "{path}" page'))
def open_path(page: Page, path: str) -> None:
    page.goto(SETTINGS.url(path), wait_until="domcontentloaded")


@when(parsers.parse('I open the raw URL path "{path}"'))
def open_raw_path(page: Page, path: str) -> None:
    """Path WITHOUT the language prefix being added, e.g. "/hi/home"."""
    page.goto(f"{SETTINGS.base_url.rstrip('/')}{path}", wait_until="domcontentloaded")


@when("I reload the page")
def reload_page(page: Page) -> None:
    page.reload(wait_until="domcontentloaded")


@when("I go back in the browser")
def browser_back(page: Page) -> None:
    page.go_back(wait_until="domcontentloaded")


@when(parsers.parse('I choose "{item}" in the navigation'))
def choose_nav_item(page: Page, item: str) -> None:
    AppShell(page).go_to(item)


# ----- URL -------------------------------------------------------------------
@then(parsers.parse('I should be on the "{path}" page'))
def should_be_on(page: Page, path: str) -> None:
    pattern = rf"/{re.escape(SETTINGS.language)}{re.escape(path)}/?(\?.*)?(#.*)?$"
    expect(page).to_have_url(re.compile(pattern), timeout=SETTINGS.navigation_timeout_ms)


@then(parsers.parse('the URL should contain "{fragment}"'))
def url_contains(page: Page, fragment: str) -> None:
    expect(page).to_have_url(re.compile(re.escape(fragment)))


@then(parsers.parse('the URL should not contain "{fragment}"'))
def url_not_contains(page: Page, fragment: str) -> None:
    expect(page).not_to_have_url(re.compile(re.escape(fragment)))


@then("I should be sent to the login page")
def sent_to_login(page: Page) -> None:
    should_be_on(page, "/login")


# ----- content ---------------------------------------------------------------
def _button(page: Page, name: str):
    """Button whose accessible name is ``name``, optionally followed by an
    icon's alt text ("Send OTP arrow"). Never matches a longer label such as
    "Resend OTP" for "Send OTP"."""
    return page.get_by_role("button", name=re.compile(rf"^\s*{re.escape(name)}(\s+\w+)?\s*$"))

@then(parsers.parse('I should see the text "{text}"'))
def see_text(page: Page, text: str) -> None:
    expect(page.get_by_text(text, exact=False).first).to_be_visible()


@then(parsers.parse('I should not see the text "{text}"'))
def not_see_text(page: Page, text: str) -> None:
    expect(page.get_by_text(text, exact=False)).to_have_count(0)


@then(parsers.parse('I should see the heading "{text}"'))
def see_heading(page: Page, text: str) -> None:
    expect(page.get_by_role("heading", name=re.compile(re.escape(text), re.I)).first).to_be_visible()


@then(parsers.parse('I should see the "{name}" button'))
def see_button(page: Page, name: str) -> None:
    expect(_button(page, name).first).to_be_visible()


@then(parsers.parse('I should not see the "{name}" button'))
def not_see_button(page: Page, name: str) -> None:
    expect(_button(page, name)).to_have_count(0)


@then(parsers.parse('the "{name}" button should be disabled'))
def button_disabled(page: Page, name: str) -> None:
    expect(_button(page, name).first).to_be_disabled()


@then(parsers.parse('the "{name}" button should be enabled'))
def button_enabled(page: Page, name: str) -> None:
    expect(_button(page, name).first).to_be_enabled()


@when(parsers.parse('I click the "{name}" button'))
def click_button(page: Page, name: str) -> None:
    _button(page, name).first.click()


@then(parsers.parse('I should see the dialog "{name}"'))
def see_dialog(page: Page, name: str) -> None:
    expect(page.get_by_role("dialog", name=name)).to_be_visible()


@then(parsers.parse('the dialog "{name}" should be closed'))
def dialog_closed(page: Page, name: str) -> None:
    expect(page.get_by_role("dialog", name=name)).to_be_hidden()


# ----- navigation menu -------------------------------------------------------
@then(parsers.parse('the navigation should offer "{item}"'))
def nav_offers(page: Page, item: str) -> None:
    AppShell(page).expect_nav_item(item, present=True)


@then(parsers.parse('the navigation should not offer "{item}"'))
def nav_not_offers(page: Page, item: str) -> None:
    AppShell(page).expect_nav_item(item, present=False)


@then(parsers.parse('the "{item}" navigation item should be active'))
def nav_active(page: Page, item: str) -> None:
    AppShell(page).expect_nav_active(item)


# ----- embedded pages (LMS dashboard, knowledge library) --------------------
def _iframe_src(page: Page, title: str) -> str:
    frame = page.locator(f'iframe[title="{title}"]')
    # LMS dashboard mounts the iframe after clearing Moodle cookies (<=1.5s).
    expect(frame).to_be_visible(timeout=SETTINGS.navigation_timeout_ms)
    expect(frame).to_have_attribute("src", re.compile(r"^https?://"))
    return frame.get_attribute("src") or ""


@then(parsers.parse('the "{title}" embedded page should load from a URL containing "{fragment}"'))
def iframe_src_contains(page: Page, title: str, fragment: str) -> None:
    src = _iframe_src(page, title)
    assert fragment in src, f"{title} iframe src {src!r} lacks {fragment!r}"


@then(parsers.parse('the "{title}" embedded page should load from a URL not containing "{fragment}"'))
def iframe_src_not_contains(page: Page, title: str, fragment: str) -> None:
    src = _iframe_src(page, title)
    assert fragment not in src, f"{title} iframe src {src!r} unexpectedly has {fragment!r}"


@then(parsers.parse('the "{title}" embedded page should load from the LMS host'))
def iframe_from_lms(page: Page, title: str) -> None:
    src = _iframe_src(page, title)
    assert src.startswith(SETTINGS.lms_host_prefix), f"{title} iframe src {src!r} is not the LMS"


@when(parsers.parse('I open the "{entry}" entry in the conversation sidebar'))
def open_sidebar_entry(page: Page, entry: str) -> None:
    ConversationSidebar(page).open_entry(entry)
