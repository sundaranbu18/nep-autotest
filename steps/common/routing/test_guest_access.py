import json
from datetime import datetime, timedelta, timezone

from playwright.sync_api import Page, expect
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("common/routing/guest_access.feature")

TICKER_URL = "**/login-ticker.json*"
TICKER = '[data-testid="login.ticker"]'


def _session_item(page: Page, key: str):
    return page.evaluate("key => window.sessionStorage.getItem(key)", key)


@then(parsers.parse('the pending "{key}" link should be "{value}"'))
def pending_equals(page: Page, key: str, value: str):
    assert _session_item(page, key) == value


@then(parsers.parse('the pending "{key}" link should mention "{value}"'))
def pending_mentions(page: Page, key: str, value: str):
    stored = _session_item(page, key)
    assert stored and value in stored, f"{key} = {stored!r}"


@then(parsers.parse('there should be no pending "{key}" link'))
def no_pending(page: Page, key: str):
    assert _session_item(page, key) is None


def _mock_ticker(page: Page, enabled: bool, text: str) -> None:
    now = datetime.now(timezone.utc)
    body = {
        "enabled": enabled,
        "position": "top",
        "startAt": (now - timedelta(hours=1)).isoformat(),
        "endAt": (now + timedelta(hours=1)).isoformat(),
        "html": {"en": f"<strong>{text}</strong>"},
    }
    page.route(
        TICKER_URL,
        lambda route: route.fulfill(
            status=200, content_type="application/json", body=json.dumps(body)
        ),
    )


@given(parsers.parse('an announcement "{text}" is live'))
def ticker_live(page: Page, text: str):
    _mock_ticker(page, True, text)


@given(parsers.parse('an announcement "{text}" is disabled'))
def ticker_disabled(page: Page, text: str):
    _mock_ticker(page, False, text)


@then(parsers.parse('the announcement ticker should show "{text}"'))
def ticker_shows(page: Page, text: str):
    expect(page.locator('[data-testid="login.ticker.content"]')).to_contain_text(text)


@when("I dismiss the announcement ticker")
def ticker_dismiss(page: Page):
    # The shell re-renders the ticker while the login route settles; a click on
    # the first instance can be lost, so dismiss once the page is idle.
    page.wait_for_load_state("networkidle")
    page.locator('[data-testid="login.ticker.close"]').click()
    stored = page.evaluate("() => window.sessionStorage.getItem('@loginTickerDismissed')")
    assert stored == "true", f"dismiss flag not stored: {stored!r}"


@then("the announcement ticker should be hidden")
def ticker_hidden(page: Page):
    # Give the fetch time to resolve before asserting absence.
    page.wait_for_load_state("networkidle")
    expect(page.locator(TICKER)).to_be_hidden()
