import re
from datetime import date, timedelta

import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import parsers, scenarios, then, when

from pages.fpo_user.buyer_pages import (
    COUNT_HEADING,
    SUCCESS_TITLE,
    BuyerConnectForm,
    BuyerDetailPage,
    BuyerListingPage,
)

scenarios("fpo_user/buyers/buyers.feature")


def _listing(page: Page) -> BuyerListingPage:
    listing = BuyerListingPage(page)
    listing.expect_loaded()
    return listing


# ----- listing ---------------------------------------------------------------
@then(parsers.parse('the buyers results heading should read "{text}"'))
def results_heading_reads(page: Page, text: str):
    expect(BuyerListingPage(page).results_heading.first).to_have_text(
        re.compile(rf"^{re.escape(text)}$", re.I)
    )


@then("the buyers results heading should show a result count")
def results_heading_count(page: Page):
    expect(BuyerListingPage(page).results_heading.first).to_have_text(COUNT_HEADING)


@then("at least one buyer card should be listed")
def at_least_one_card(page: Page):
    expect(_listing(page).cards.first).to_be_visible()


@then(parsers.parse('every buyer card should show a name, "{moq}" and "{period}"'))
def every_card_has_details(page: Page, moq: str, period: str):
    listing = _listing(page)
    expect(listing.cards.first).to_be_visible()
    for card in listing.cards.all():
        lines = [line.strip() for line in card.inner_text().splitlines() if line.strip()]
        assert lines and lines[0], "A buyer card is missing its name"
        assert moq in lines, f"{lines[0]!r} card has no {moq!r}"
        assert period in lines, f"{lines[0]!r} card has no {period!r}"


@when("I search buyers for the name on the first card")
def search_first_name(page: Page, scenario_state: dict):
    listing = _listing(page)
    name = listing.first_card_name()
    scenario_state["search"] = name
    listing.search_for(name)


@when(parsers.parse('I search buyers for "{text}"'))
def search_text(page: Page, text: str, scenario_state: dict):
    scenario_state["search"] = text
    _listing(page).search_for(text)


@then("every listed buyer should match the search")
def results_match_search(page: Page, scenario_state: dict):
    listing = BuyerListingPage(page)
    expect(listing.results_heading.first).to_have_text(COUNT_HEADING)
    terms = scenario_state["search"].casefold().split()
    names = [listing.card_name(card) for card in listing.cards.all()]
    assert names, "Search returned no buyers"
    unmatched = [n for n in names if not any(t in n.casefold() for t in terms)]
    assert not unmatched, f"Buyers not matching the search: {unmatched!r}"


@when("I clear the buyer search")
def clear_search(page: Page):
    BuyerListingPage(page).clear_search()


@then("the buyer search box should be empty")
def search_empty(page: Page):
    expect(BuyerListingPage(page).search).to_have_value("")


@then("the buyer search box should still hold the searched name")
def search_kept(page: Page, scenario_state: dict):
    expect(BuyerListingPage(page).search).to_have_value(scenario_state["search"])


@when(parsers.parse('I tick the first option in the "{group}" buyer filter'))
def tick_first(page: Page, group: str, scenario_state: dict):
    scenario_state["ticked"] = _listing(page).tick_first_option(group)


@then("the buyer filter badge should show 1 filter applied")
def badge_one(page: Page):
    expect(BuyerListingPage(page).filter_badge.first).to_have_text("1")


@then("every listed buyer card should be for the ticked crop")
def cards_for_crop(page: Page, scenario_state: dict):
    crop = scenario_state["ticked"]
    listing = BuyerListingPage(page)
    for card in listing.cards.all():
        expect(card).to_contain_text(crop)


@then("no buyer filter should be ticked")
def none_ticked(page: Page):
    expect(page.locator('[role="checkbox"][aria-checked="true"]')).to_have_count(0)
    expect(BuyerListingPage(page).filter_badge).to_have_count(0)


@then(parsers.parse('the buyer filter groups "{groups}" should be shown'))
def filter_groups(page: Page, groups: str):
    listing = _listing(page)
    for group in [g.strip() for g in groups.split(",")]:
        expect(listing.filter_group(group)).to_be_visible()


# ----- detail ----------------------------------------------------------------
@when("I open the first buyer card")
def open_first(page: Page, scenario_state: dict):
    listing = _listing(page)
    expect(listing.cards.first).to_be_visible()
    scenario_state["buyer"] = listing.open_card(listing.cards.first)


@when(parsers.parse('I open a buyer card with status "{status}"'))
def open_with_status(page: Page, status: str, scenario_state: dict):
    listing = _listing(page)
    expect(listing.cards.first).to_be_visible()
    card = listing.cards.filter(has_text=re.compile(rf"\b{re.escape(status)}\b"))
    if not card.count():
        pytest.skip(f"No buyer card with status {status!r} for this persona on this environment")
    scenario_state["buyer"] = listing.open_card(card.first)


# Buyers whose state another journey depends on, so this suite never sends
# them a request: fpo_buyers_journey.feature needs Priya K's earlier request
# to stay declined ("You sent a request on ...").
RESERVED_BUYERS = ("Priya K",)


@when("I open a buyer listing I can still request")
def open_requestable(page: Page, scenario_state: dict):
    listing = BuyerListingPage(page)
    listing.open()
    listing.expect_loaded()
    expect(listing.cards.first).to_be_visible()
    candidates = listing.cards.filter(has_not_text=re.compile(r"Request sent|Accepted"))
    for name in RESERVED_BUYERS:
        candidates = candidates.filter(has_not_text=name)
    if not candidates.count():
        pytest.skip("Every buyer-crop already has a request; nothing left to request")
    scenario_state["buyer"] = listing.open_card(candidates.first)
    detail = BuyerDetailPage(page)
    detail.expect_loaded()
    expect(detail.send_request_button.first).to_be_visible()


@then("the buyer detail page should show the buyer name as the main heading")
def detail_heading(page: Page, scenario_state: dict):
    detail = BuyerDetailPage(page)
    detail.expect_loaded()
    if "buyer" in scenario_state:
        expect(detail.title).to_have_text(scenario_state["buyer"])


@then("the buyer detail page should show its trade sections")
def detail_sections(page: Page):
    BuyerDetailPage(page).expect_sections()


@when(parsers.parse('I change the crop in the buyer URL to "{crop}"'))
def change_crop(page: Page, crop: str):
    BuyerDetailPage(page).expect_loaded()
    base, _, _ = page.url.rstrip("/").rpartition("/")
    page.goto(f"{base}/{crop}", wait_until="domcontentloaded")


@then("the buyer contact card should be visible")
def contact_card(page: Page):
    detail = BuyerDetailPage(page)
    expect(detail.contact_card).to_be_visible()
    expect(detail.contact_card.locator('a[href^="tel:"], a[href^="mailto:"]').first).to_be_visible()


# ----- connection request form ---------------------------------------------
@then("the crop name and variety field should be prefilled and read-only")
def crop_prefilled(page: Page, scenario_state: dict):
    form = BuyerConnectForm(page)
    expect(form.crop).not_to_have_value("")
    expect(form.crop).to_have_attribute("readonly", re.compile(".*"))


@when("I submit the connection request form")
def submit_form(page: Page):
    BuyerConnectForm(page).submit()


@then(parsers.parse('the connection request form should show {count:d} "{message}" errors'))
def form_errors_count(page: Page, count: int, message: str):
    errors = BuyerConnectForm(page).errors.filter(has_text=message)
    expect(errors).to_have_count(count)


@then(parsers.parse('the connection request form should show "{message}"'))
def form_error(page: Page, message: str):
    expect(BuyerConnectForm(page).errors.filter(has_text=message).first).to_be_visible()


@then(parsers.parse('the dialog "{name}" should still be open'))
def dialog_open(page: Page, name: str):
    expect(page.get_by_role("dialog", name=name)).to_be_visible()


@when(parsers.parse('I enter "{value}" as the available quantity'))
def enter_quantity(page: Page, value: str):
    BuyerConnectForm(page).fill(BuyerConnectForm(page).quantity, value)


@when(parsers.parse('I type "{value}" as the available quantity'))
def type_quantity(page: Page, value: str):
    form = BuyerConnectForm(page)
    form.quantity.click()
    form.quantity.press_sequentially(value)


@then(parsers.parse('the available quantity should read "{value}"'))
def quantity_reads(page: Page, value: str):
    expect(BuyerConnectForm(page).quantity).to_have_value(value)


@when("I choose today as the available-from date")
def choose_today(page: Page):
    BuyerConnectForm(page).choose_today()


@then("the available-from date should not allow dates before today")
def date_min_today(page: Page):
    form = BuyerConnectForm(page)
    expect(form.available_from).to_have_attribute("min", date.today().isoformat())
    # Typing a past date anyway is rejected on submit.
    form.fill(form.quantity, "500 quintals")
    form.fill(form.available_from, (date.today() - timedelta(days=1)).isoformat())
    form.submit()
    expect(form.errors.filter(has_text="Available from cannot be a past date")).to_be_visible()


@when(parsers.parse('I attach the file "{name}" as the crop photo'))
def attach_photo(page: Page, name: str, test_data_dir):
    BuyerConnectForm(page).attach(test_data_dir / "files" / name)


@when(parsers.parse('I enter "{text}" as additional information'))
def additional_info(page: Page, text: str):
    form = BuyerConnectForm(page)
    form.fill(form.additional_info, text)


@when("I close the connection request form")
def close_form(page: Page):
    BuyerConnectForm(page).close()


@when("I close the success dialog")
def close_success(page: Page):
    dialog = page.get_by_role("dialog", name=SUCCESS_TITLE)
    dialog.get_by_role("button", name="Close").click()
    expect(dialog).to_be_hidden()


@then("the buyer detail should show the request as sent today")
def request_sent_today(page: Page):
    expect(page.get_by_text(re.compile(r"^Request sent( on .+)?$")).first).to_be_visible()
    expect(BuyerDetailPage(page).send_request_button).to_have_count(0)


@then(parsers.parse('the requested buyer card should show "{status}"'))
def requested_card_status(page: Page, status: str, scenario_state: dict):
    listing = _listing(page)
    card = listing.cards.filter(has_text=scenario_state["buyer"]).filter(has_text=status)
    expect(card.first).to_be_visible()


@then("the available quantity should be empty")
def quantity_empty(page: Page):
    expect(BuyerConnectForm(page).quantity).to_have_value("")
