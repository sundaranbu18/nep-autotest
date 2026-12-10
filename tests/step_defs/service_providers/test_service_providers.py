import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import parsers, scenarios, then, when

from pages.service_providers.service_provider_pages import (
    ServiceProviderProfilePage,
    ServiceProvidersPage,
)

scenarios("service_providers/service_providers.feature")


def _directory(page: Page) -> ServiceProvidersPage:
    directory = ServiceProvidersPage(page)
    directory.expect_loaded()
    expect(directory.rows.first).to_be_visible()
    return directory


def _row_name(row) -> str:
    # Header text: category tag, then the provider name on its own line.
    lines = [line.strip() for line in row.inner_text().splitlines() if line.strip()]
    return lines[1] if len(lines) > 1 else lines[0]


@when("I choose the first service provider category")
def choose_category(page: Page, scenario_state: dict):
    directory = _directory(page)
    category = directory.category_buttons().first
    if not category.count():
        pytest.skip("No service provider categories returned by the API")
    scenario_state["category"] = category.inner_text().strip()
    directory.click(category)


@then("every service provider row should be tagged with the chosen category")
def rows_in_category(page: Page, scenario_state: dict):
    directory = _directory(page)
    for row in directory.rows.all():
        expect(row).to_contain_text(scenario_state["category"])


@when("I search service providers for the name of the first row")
def search_first(page: Page, scenario_state: dict):
    directory = _directory(page)
    name = _row_name(directory.rows.first)
    scenario_state["search"] = name
    directory.fill(directory.search, name)


@when(parsers.parse('I search service providers for "{text}"'))
def search_text(page: Page, text: str):
    directory = ServiceProvidersPage(page)
    directory.expect_loaded()
    directory.fill(directory.search, text)


@then("every service provider row should match the search")
def rows_match(page: Page, scenario_state: dict):
    directory = _directory(page)
    terms = scenario_state["search"].casefold().split()
    for row in directory.rows.all():
        text = row.inner_text().casefold()
        assert any(t in text for t in terms), f"Row does not match search: {text[:80]!r}"


@when("I expand the first service provider row")
def expand_first(page: Page):
    directory = _directory(page)
    directory.click(directory.rows.first)


@then("the first service provider row should be expanded")
def first_expanded(page: Page):
    expect(ServiceProvidersPage(page).rows.first).to_have_attribute("aria-expanded", "true")


@then("loading more service providers should add rows when more exist")
def load_more(page: Page):
    directory = _directory(page)
    if not directory.load_more.count():
        pytest.skip("Fewer than one page of providers; nothing more to load")
    before = directory.rows.count()
    directory.click(directory.load_more)
    expect(directory.rows).not_to_have_count(before)
    assert directory.rows.count() > before


@when("I open the full profile of the first service provider")
def open_profile(page: Page, scenario_state: dict):
    directory = _directory(page)
    row = directory.rows.first
    scenario_state["provider"] = _row_name(row)
    directory.click(row)
    target = page.get_by_role("button", name="View full profile").or_(
        page.get_by_role("button", name="Send connection request")
    )
    directory.click(target.first)


@then("the service provider profile should show the provider name as the main heading")
def profile_heading(page: Page, scenario_state: dict):
    expect(ServiceProviderProfilePage(page).title).to_contain_text(scenario_state["provider"])


@when("I open a service provider I have not contacted yet")
def open_uncontacted(page: Page, scenario_state: dict):
    directory = ServiceProvidersPage(page)
    directory.open()
    directory = _directory(page)
    row = directory.rows.filter(has_not_text="Request sent").first
    if not row.count():
        pytest.skip("Every service provider already has a request")
    scenario_state["provider"] = _row_name(row)
    directory.click(row)
    directory.click(page.get_by_role("button", name="Send connection request").first)
    expect(page.get_by_text("Request connect", exact=True)).to_be_visible()


@when("I tick the service provider consent box")
def tick_consent(page: Page):
    profile = ServiceProviderProfilePage(page)
    profile.click(profile.consent)
    expect(profile.consent).to_be_checked()


@when(parsers.parse('I fill the service provider form with website "{website}"'))
def fill_form(page: Page, website: str):
    ServiceProviderProfilePage(page).fill_form(website)


@then(parsers.parse('I should see {count:d} service provider "{message}" errors'))
def required_errors(page: Page, count: int, message: str):
    expect(page.get_by_text(message, exact=True)).to_have_count(count)


@then(parsers.parse('the contacted service provider row should show "{status}"'))
def row_status(page: Page, status: str, scenario_state: dict):
    directory = _directory(page)
    expect(directory.rows.filter(has_text=scenario_state["provider"]).first).to_contain_text(status)
