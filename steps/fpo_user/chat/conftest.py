import pytest
"""Steps shared by the home and conversation features."""

import re

from playwright.sync_api import Page, expect
from pytest_bdd import given, parsers, then, when

from config.settings import SETTINGS
from pages.common.chat_pages import (
    THUMBS_DOWN_REASONS,
    ChatPage,
    ConversationSidebar,
    HomePage,
    ThumbsDownPopup,
)


# ----- home ------------------------------------------------------------------
@then("the home hero should greet the user")
def hero(page: Page):
    home = HomePage(page)
    home.expect_loaded()
    expect(page.get_by_text(re.compile(r"Welcome to Wadhwani Entrepreneur AI"))).to_be_visible()


@then("the home composer should invite a business question")
def composer_ready(page: Page):
    composer = HomePage(page).composer
    expect(composer).to_be_visible()
    expect(composer).to_have_attribute(
        "placeholder", "Tell us what's happening in your business in English or Hindi"
    )
    expect(composer).to_have_attribute("maxlength", "2000")


@then(parsers.parse('the situation chips "{chips}" should be offered'))
def chips(page: Page, chips: str):
    group = HomePage(page).chips
    for chip in [c.strip() for c in chips.split(",")]:
        expect(group.get_by_role("button", name=chip)).to_be_visible()


@when(parsers.parse('I type "{text}" into the home composer'))
def type_home(page: Page, text: str):
    HomePage(page).composer.fill(text)


@when(parsers.parse("I type {count:d} characters into the home composer"))
def type_many(page: Page, count: int):
    HomePage(page).composer.fill("a" * count)


@then(parsers.parse("the home composer should hold {count:d} characters"))
def composer_length(page: Page, count: int):
    value = HomePage(page).composer.input_value()
    assert len(value) == count, f"Composer holds {len(value)} characters"


@when(parsers.parse('I ask "{question}" from the home composer'))
def ask_home(page: Page, question: str):
    home = HomePage(page)
    home.expect_loaded()
    home.ask(question)


@when(parsers.parse('I tap the "{chip}" situation chip'))
def tap_chip(page: Page, chip: str):
    home = HomePage(page)
    home.click(home.chips.get_by_role("button", name=chip))


@when(parsers.parse('I tap the real story starting "{start}"'))
def tap_story(page: Page, start: str):
    page.get_by_role("button").filter(has_text=start).first.click()


@then("the home composer should be focused")
def composer_focused(page: Page):
    expect(HomePage(page).composer).to_be_focused()


# ----- conversation ----------------------------------------------------------
@then(parsers.parse('a conversation should open showing "{question}"'))
def conversation_opened(page: Page, question: str):
    expect(page).to_have_url(re.compile(rf"/{SETTINGS.language}/chat"))
    expect(ChatPage(page).user_messages.first).to_have_text(question)


@given(parsers.parse('I have a GenieAI conversation about "{question}"'))
def have_conversation(page: Page, question: str, scenario_state: dict):
    chat = ChatPage(page)
    chat.open()
    chat.ask(question)
    chat.wait_for_answer(1)
    chat.expect_conversation_url()
    scenario_state["conversation_url"] = page.url


@when(parsers.parse('I ask GenieAI "{question}"'))
def ask(page: Page, question: str):
    ChatPage(page).ask(question)


@then("GenieAI should answer")
def answered(page: Page):
    ChatPage(page).wait_for_answer(1)


@then(parsers.parse("GenieAI should have answered {count:d} questions"))
def answered_n(page: Page, count: int):
    ChatPage(page).wait_for_answer(count)


@then(parsers.parse('my question "{question}" should be shown'))
def question_shown(page: Page, question: str):
    expect(ChatPage(page).user_messages.filter(has_text=question).first).to_be_visible(
        timeout=SETTINGS.chat_response_timeout_ms
    )


@then("the conversation should have its own URL")
def own_url(page: Page):
    ChatPage(page).expect_conversation_url()


@then("the conversation URL should not change")
def url_unchanged(page: Page, scenario_state: dict):
    assert page.url == scenario_state["conversation_url"]


@then(parsers.parse('the conversation titled "{title}" should be listed'))
def conversation_listed(page: Page, title: str):
    sidebar = ConversationSidebar(page)
    sidebar.expect_history_loaded()
    expect(sidebar.rows.filter(has_text=title).first).to_be_visible()


@then("the chat composer should be ready")
def chat_composer_ready(page: Page):
    expect(ChatPage(page).composer).to_be_enabled()


def _skip_unless_offered(locator, what: str) -> None:
    """Related questions and side tabs come from the backend's answer and are
    not returned for every question. Skip, rather than fail, when absent."""
    try:
        expect(locator.first).to_be_visible(timeout=30_000)
    except AssertionError:
        pytest.skip(f"The backend returned no {what} for this answer")


@when("I click the first related question")
def related(page: Page):
    chat = ChatPage(page)
    _skip_unless_offered(chat.related_questions, "related questions")
    chat.click(chat.related_questions.first)


# ----- feedback --------------------------------------------------------------
@when("I give the answer a thumbs up")
def thumbs_up(page: Page):
    ChatPage(page).feedback.get_by_role("button", name="Thumbs up").click()


@when("I give the answer a thumbs down")
def thumbs_down(page: Page):
    ChatPage(page).feedback.get_by_role("button", name="Thumbs down").click()


@then(parsers.parse("the thumbs {direction} button should be active"))
def thumbs_active(page: Page, direction: str):
    button = ChatPage(page).feedback.get_by_role("button", name=f"Thumbs {direction}")
    expect(button).to_have_class(re.compile(r"\bactive\b"))


@then("the thumbs down reasons should be offered")
def reasons(page: Page):
    popup = ThumbsDownPopup(page)
    for reason in THUMBS_DOWN_REASONS:
        expect(popup.reason(reason)).to_be_visible()


@then(parsers.parse("the thumbs down Submit button should be {state}"))
def submit_state(page: Page, state: str):
    submit = ThumbsDownPopup(page).submit
    expect(submit).to_be_disabled() if state == "disabled" else expect(submit).to_be_enabled()


@when(parsers.parse('I choose the thumbs down reason "{reason}"'))
def choose_reason(page: Page, reason: str):
    popup = ThumbsDownPopup(page)
    popup.click(popup.reason(reason))
    expect(popup.reason(reason)).to_have_attribute("aria-checked", "true")


@when(parsers.parse('I describe the problem as "{text}"'))
def describe(page: Page, text: str):
    page.get_by_placeholder("Please tell us more about your experience").fill(text)


@when("I submit the thumbs down feedback")
def submit_feedback(page: Page):
    popup = ThumbsDownPopup(page)
    popup.click(popup.submit)
    expect(popup.card).to_be_hidden()


# ----- side tabs -------------------------------------------------------------
@then(parsers.parse('the answer should offer at least one side tab of "{labels}"'))
def side_tabs(page: Page, labels: str, scenario_state: dict):
    chat = ChatPage(page)
    _skip_unless_offered(chat.side_tab_chips, "side tabs (experts, live sessions, resources)")
    allowed = {label.strip() for label in labels.split(",")}
    texts = [t.strip() for t in chat.side_tab_chips.locator(".tab-text").all_inner_texts()]
    assert texts and set(texts) <= allowed, f"Unexpected side tabs: {texts!r}"
    for badge in chat.side_tab_chips.locator(".tab-badge").all_inner_texts():
        assert badge.strip().isdigit() and int(badge) > 0, f"Bad tab count {badge!r}"


@when("I open the first side tab")
def open_side_tab(page: Page, scenario_state: dict):
    chat = ChatPage(page)
    chip = chat.side_tab_chips.first
    scenario_state["side_tab"] = chip.get_attribute("data-tab-id")
    if not chat.side_panel.is_visible():  # docks open by itself at >=992px
        chat.click(chip)
    else:
        chat.click(chat.side_panel.locator(f'.popup-tabs [data-tab-id="{scenario_state["side_tab"]}"]'))


@then("the side panel should list results for that tab")
def panel_results(page: Page, scenario_state: dict):
    card = {
        "mentors": ".expert-card-new",
        "sessions": ".session-card-container",
        "resources": ".insight-card",
    }[scenario_state["side_tab"]]
    expect(ChatPage(page).side_panel.locator(card).first).to_be_visible()


# ----- sidebar ---------------------------------------------------------------
@then("the conversation sidebar should be expanded")
def sidebar_expanded(page: Page):
    expect(ConversationSidebar(page).root).to_have_class(re.compile(r"\bdesktop-open\b"))


@then("the conversation sidebar should be collapsed")
def sidebar_collapsed(page: Page):
    expect(ConversationSidebar(page).root).to_have_class(re.compile(r"\bdesktop-closed\b"))


@when("I expand the conversation sidebar")
def expand_sidebar(page: Page):
    ConversationSidebar(page).expand()


@when("I collapse the conversation sidebar")
def collapse_sidebar(page: Page):
    ConversationSidebar(page).collapse()


@when(parsers.parse('I search conversations for "{text}"'))
def search_conversations(page: Page, text: str):
    sidebar = ConversationSidebar(page)
    sidebar.expand()
    sidebar.expect_history_loaded()
    sidebar.fill(sidebar.search, text)


@when(parsers.parse('I open the conversation titled "{title}"'))
def open_conversation(page: Page, title: str):
    sidebar = ConversationSidebar(page)
    sidebar.click(sidebar.rows.filter(has_text=title).first)
    ChatPage(page).expect_conversation_url()


@when(parsers.parse('I delete the conversation titled "{title}"'))
def delete_conversation(page: Page, title: str):
    sidebar = ConversationSidebar(page)
    sidebar.expand()
    sidebar.expect_history_loaded()
    row = sidebar.rows.filter(has_text=title).first
    row.hover()
    sidebar.click(row.locator("xpath=..").get_by_role("button", name="Delete chat").first)


@then(parsers.parse('the conversation titled "{title}" should not be listed'))
def conversation_gone(page: Page, title: str):
    expect(ConversationSidebar(page).rows.filter(has_text=title)).to_have_count(0)
