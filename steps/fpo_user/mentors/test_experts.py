import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import parsers, scenarios, then, when

from pages.fpo_user.expert_pages import BrowseExpertsPage, ExpertCard

scenarios("fpo_user/mentors/experts.feature")


def _experts(page: Page) -> BrowseExpertsPage:
    experts = BrowseExpertsPage(page)
    experts.expect_loaded()
    return experts


@then("at least one expert card should be listed")
def cards_listed(page: Page):
    expect(_experts(page).cards.first).to_be_visible()


@then(parsers.parse('the expert filters "{names}" should be offered'))
def facets_offered(page: Page, names: str):
    experts = _experts(page)
    for name in [n.strip() for n in names.split(",")]:
        expect(experts.facet(name)).to_be_visible()


@then(parsers.parse('the expert filter "{name}" should not be offered'))
def facet_absent(page: Page, name: str):
    expect(_experts(page).facet(name)).to_have_count(0)


@when(parsers.parse('I search experts for "{text}"'))
def search(page: Page, text: str, scenario_state: dict):
    experts = _experts(page)
    scenario_state["search"] = text
    experts.fill(experts.search, text)


@when("I search experts for the first expert's first name")
def search_first(page: Page, scenario_state: dict):
    experts = _experts(page)
    expect(experts.cards.first).to_be_visible()
    first_name = experts.card_name(experts.cards.first).split()[0]
    if len(first_name) < 3:
        pytest.skip("First expert's first name is too short to search (needs 3+ chars)")
    scenario_state["search"] = first_name
    experts.fill(experts.search, first_name)


@then("an expert name suggestion should be offered")
def suggestion(page: Page, scenario_state: dict):
    term = scenario_state["search"]
    expect(
        page.get_by_role("button").filter(has_text=term).first
    ).to_be_visible()


@then("every expert card should match the expert search")
def cards_match(page: Page, scenario_state: dict):
    experts = _experts(page)
    term = scenario_state["search"].casefold()
    expect(experts.cards.first).to_be_visible()
    for card in experts.cards.all():
        assert term in experts.card_name(card).casefold(), (
            f"Expert {experts.card_name(card)!r} does not match {term!r}"
        )


@then("the expert search box should be empty")
def search_empty(page: Page):
    expect(BrowseExpertsPage(page).search).to_have_value("")


@when(parsers.parse('I pick the first option of the "{facet}" expert filter'))
def pick_facet(page: Page, facet: str):
    experts = _experts(page)
    experts.click(experts.facet(facet))
    option = page.get_by_role("listbox").get_by_role("option").first
    experts.click(option)
    expect(option).to_have_attribute("aria-selected", "true")
    page.keyboard.press("Escape")
    page.get_by_role("heading", name="Experts", exact=True).click()


@then(parsers.parse('the "{facet}" expert filter should show a count of {count:d}'))
def facet_count(page: Page, facet: str, count: int):
    expect(BrowseExpertsPage(page).facet(facet)).to_contain_text(str(count))


@then("loading more experts should add cards when more exist")
def load_more(page: Page):
    experts = _experts(page)
    expect(experts.cards.first).to_be_visible()
    if not experts.load_more.count():
        pytest.skip("12 or fewer experts; nothing more to load")
    before = experts.cards.count()
    experts.click(experts.load_more)
    expect(experts.cards).not_to_have_count(before)


@then(parsers.parse('the first expert card should show the "{a}" and "{b}" tabs'))
def card_tabs(page: Page, a: str, b: str):
    card = _experts(page).cards.first
    for tab in (a, b):
        expect(card.locator("button.expert-card-tab", has_text=tab)).to_be_visible()


@then(parsers.parse('the first expert card should show "{a}" and "{b}"'))
def card_text(page: Page, a: str, b: str):
    card = _experts(page).cards.first
    expect(card.get_by_text("Loading profile...")).to_have_count(0, timeout=30_000)
    for text in (a, b):
        expect(card.get_by_text(text, exact=True).first).to_be_visible()


@when("I start a meeting request with the first available expert")
def start_request(page: Page, scenario_state: dict):
    experts = _experts(page)
    expect(experts.cards.first).to_be_visible()
    open_button = "button.request-meeting-button:not(.disabled)"
    index = next(
        (i for i, c in enumerate(experts.cards.all()) if c.locator(open_button).count()),
        None,
    )
    if index is None:
        pytest.skip("No expert currently accepts a new meeting request from this persona")
    # Pin the card by position: once the slot picker opens, the card no
    # longer matches a filter on its request button.
    card = ExpertCard(page, experts.cards.nth(index))
    card.start_request()
    scenario_state["expert_card"] = card


@when("I go back to the expert profile from the slot picker")
def back_to_profile(page: Page, scenario_state: dict):
    card: ExpertCard = scenario_state["expert_card"]
    card.click(card.card.get_by_role("button", name="Back to Profile"))


@when("I pick the first open meeting slot")
def pick_slot(scenario_state: dict):
    scenario_state["expert_card"].pick_first_slot()


@when("I fill the FPO meeting request form")
def fill_form(scenario_state: dict):
    scenario_state["expert_card"].fill_fpo_form()
