import re

import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import given, parsers, scenarios, then, when

from pages.fpo_user.community_pages import CommunityPage, CommunityProfilePage

scenarios("fpo_user/community/community.feature")


def _community(page: Page) -> CommunityPage:
    community = CommunityPage(page)
    community.expect_loaded()
    return community


def _cards_or_skip(community: CommunityPage, what: str):
    try:
        expect(community.cards.first).to_be_visible(timeout=15_000)
    except AssertionError:
        pytest.skip(f"No {what} for this persona on this environment")
    return community.cards.all()


# ----- tabs ------------------------------------------------------------------
@then(parsers.parse('the "{tab}" community tab should be selected'))
def tab_selected(page: Page, tab: str):
    expect(_community(page).tab(tab)).to_have_attribute("aria-selected", "true")


@when(parsers.parse('I select the "{tab}" community tab'))
def select_tab(page: Page, tab: str):
    _community(page).select_tab(tab)


# ----- explore ---------------------------------------------------------------
@then("at least one founder card should be listed")
def founder_cards(page: Page):
    expect(_community(page).cards.first).to_be_visible()


@then(parsers.parse('every founder card should show "{a}" and "{b}"'))
def card_rows(page: Page, a: str, b: str):
    community = _community(page)
    expect(community.cards.first).to_be_visible()
    for card in community.cards.all():
        expect(card.get_by_role("heading", level=3)).not_to_have_text("")
        for label in (a, b):
            expect(card.get_by_text(label, exact=True).first).to_be_visible()


@then(parsers.parse('every Explore card should offer "{action}"'))
def explore_action(page: Page, action: str):
    community = _community(page)
    for card in community.cards.all():
        expect(card.get_by_role("button", name=action)).to_be_visible()
        expect(
            card.get_by_role("button", name=re.compile(r"^(Connect now|Request sent|Connected)$"))
        ).to_be_visible()


@when(parsers.parse('I search the community for "{text}"'))
def search_text(page: Page, text: str, scenario_state: dict):
    scenario_state["search"] = text
    community = _community(page)
    community.fill(community.search, text)


@when("I search the community for the first founder's name")
def search_first(page: Page, scenario_state: dict):
    community = _community(page)
    expect(community.cards.first).to_be_visible()
    name = community.card_name(community.cards.first)
    scenario_state["search"] = name
    community.fill(community.search, name)


@then("every founder card should match the community search")
def search_matches(page: Page, scenario_state: dict):
    community = CommunityPage(page)
    term = scenario_state["search"]
    expect(community.cards.first).to_be_visible()
    # The search is debounced: wait until no non-matching card is left.
    expect(
        community.cards.filter(has_not_text=re.compile(re.escape(term), re.I))
    ).to_have_count(0)


# ----- filters ---------------------------------------------------------------
@then(parsers.parse('the "{name}" community filter should be disabled'))
def filter_disabled(page: Page, name: str):
    expect(_community(page).filter(name)).to_be_disabled()


@then(parsers.parse('the "{name}" community filter should be enabled'))
def filter_enabled(page: Page, name: str):
    expect(_community(page).filter(name)).to_be_enabled(timeout=15_000)


@when(parsers.parse('I pick the first option of the "{name}" community filter'))
def pick_first(page: Page, name: str, scenario_state: dict):
    label = _community(page).pick_first_option(name)
    if label is None:
        pytest.skip(f"No options returned for the {name} community filter")
    scenario_state.setdefault("picked", {})[name] = label


@when(parsers.parse('I reset the "{name}" community filter'))
def reset_filter(page: Page, name: str):
    _community(page).reset_filter(name)


@then(parsers.parse('the "{name}" community filter should show the picked option'))
def filter_shows_pick(page: Page, name: str, scenario_state: dict):
    expect(CommunityPage(page).filter(name)).to_contain_text(scenario_state["picked"][name])


@then(parsers.parse('the "{name}" community filter should show no selection'))
def filter_no_selection(page: Page, name: str):
    # With nothing picked the trigger shows its own label.
    expect(CommunityPage(page).filter(name)).to_have_text(re.compile(rf"^\s*{re.escape(name)}\s*$"))


# ----- profile ---------------------------------------------------------------
@when("I open the profile of the first founder card")
def open_first_profile(page: Page, scenario_state: dict):
    community = _community(page)
    card = community.cards.first
    expect(card).to_be_visible()
    scenario_state["founder"] = community.card_name(card)
    community.click(card.get_by_role("button", name="View profile"))


@then("the community profile should show the founder's name")
def profile_name(page: Page, scenario_state: dict):
    expect(CommunityProfilePage(page).name).to_have_text(scenario_state["founder"])


# ----- tabs content ----------------------------------------------------------
@then(parsers.parse('each connection card should show a contact with a "{button}" button'))
def connection_cards(page: Page, button: str):
    for card in _cards_or_skip(_community(page), "connections"):
        expect(card.get_by_role("button", name=button, exact=True).first).to_be_visible()


@then(parsers.parse('each received request card should offer "{a}" and "{b}"'))
def received_cards(page: Page, a: str, b: str):
    for card in _cards_or_skip(_community(page), "received requests"):
        expect(card.get_by_text("Wants to connect with you")).to_be_visible()
        for name in (a, b):
            expect(card.get_by_role("button", name=name, exact=True)).to_be_visible()


@then(parsers.parse('each sent request card should offer "{action}"'))
def sent_cards(page: Page, action: str):
    for card in _cards_or_skip(_community(page), "sent requests"):
        expect(card.get_by_text("You have sent the request")).to_be_visible()
        expect(card.get_by_role("button", name=action, exact=True)).to_be_visible()


# ----- mutations (@destructive) ----------------------------------------------
def _connect_first_available(page: Page, scenario_state: dict) -> None:
    community = _community(page)
    expect(community.cards.first).to_be_visible()
    card = community.cards.filter(has=page.get_by_role("button", name="Connect now")).first
    if not card.count():
        pytest.skip("No founder left to connect with on Explore")
    scenario_state["founder"] = community.card_name(card)
    community.click(card.get_by_role("button", name="Connect now"))


@when("I connect with the first founder I am not yet connected to")
def connect_first(page: Page, scenario_state: dict):
    _connect_first_available(page, scenario_state)


@given("I have a pending community request to a founder")
def pending_request(page: Page, scenario_state: dict):
    community = CommunityPage(page)
    community.open("/community?tab=explore")
    _connect_first_available(page, scenario_state)
    expect(
        community.card_for(scenario_state["founder"]).get_by_role("button", name="Request sent")
    ).to_be_visible()


@then(parsers.parse('that founder\'s card should show a disabled "{label}" button'))
def founder_button_disabled(page: Page, label: str, scenario_state: dict):
    button = CommunityPage(page).card_for(scenario_state["founder"]).get_by_role("button", name=label)
    expect(button).to_be_disabled()


@when("I withdraw the request to that founder")
def withdraw(page: Page, scenario_state: dict):
    community = _community(page)
    community.click(
        community.card_for(scenario_state["founder"]).get_by_role("button", name="Withdraw")
    )


@when("I decline the first received request")
def decline_first(page: Page, scenario_state: dict):
    community = _community(page)
    cards = _cards_or_skip(community, "received requests")
    scenario_state["founder"] = community.card_name(cards[0])
    community.click(cards[0].get_by_role("button", name="Decline"))


@then("that founder should be listed")
def founder_listed(page: Page, scenario_state: dict):
    expect(_community(page).card_for(scenario_state["founder"])).to_be_visible()


@then("that founder should not be listed")
def founder_not_listed(page: Page, scenario_state: dict):
    expect(_community(page).card_for(scenario_state["founder"])).to_have_count(0)
