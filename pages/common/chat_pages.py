"""Home (/home), GenieAI conversation (/chat, /chat/:id) and the conversation
history sidebar. Selectors from liftoff-web HomeLanding, ChatPage,
ChatHistorySidebar, ThumbsDownPopup, TabPopup (no data-testids exist, except
inside A2UI question cards)."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, expect

from core.base_page import BasePage

HOME_TITLE = re.compile(r"what's urgent in your business", re.I)
SITUATION_CHIPS = (
    "Cash is tight",
    "Got a GST or legal notice",
    "Need staff urgently",
    "Lost a key customer",
    "Grow my business",
)
THUMBS_DOWN_REASONS = (
    "Not factually accurate",
    "Poorly structured response",
    "Lacks relevant context",
    "Others",
)


class HomePage(BasePage):
    PATH = "/home"

    @property
    def composer(self) -> Locator:
        return self.page.locator("#home-ask")

    @property
    def send(self) -> Locator:
        return self.page.get_by_role("button", name="Send", exact=True)

    @property
    def chips(self) -> Locator:
        return self.page.get_by_role("group", name="Or tap what's closest to your situation")

    def expect_loaded(self) -> None:
        self.expect_visible(self.page.locator("#home-hero-title"))
        expect(self.page.locator("#home-hero-title")).to_have_text(HOME_TITLE)

    def ask(self, question: str) -> None:
        self.fill(self.composer, question)
        self.click(self.send)


class ChatPage(BasePage):
    PATH = "/chat"

    @property
    def composer(self) -> Locator:
        return self.page.get_by_placeholder("Ask anything about entrepreneurship")

    @property
    def send(self) -> Locator:
        return self.page.locator(".venture-box-voice-button")

    @property
    def title(self) -> Locator:
        return self.page.locator(".chat-title")

    @property
    def user_messages(self) -> Locator:
        return self.page.locator(".user-message-container[data-turn-id] .user-message-text")

    @property
    def answers(self) -> Locator:
        return self.page.locator(".ai-response-container[data-turn-id] .regular-text")

    @property
    def responding(self) -> Locator:
        return self.page.locator('[aria-label="Assistant is responding"]')

    @property
    def related_questions(self) -> Locator:
        return self.page.locator(".related-question-button")

    @property
    def feedback(self) -> Locator:
        return self.page.locator(".new-response-area .feedback-sticky")

    @property
    def side_tab_chips(self) -> Locator:
        return self.page.locator(".loader-tabs-container .tab-item[data-tab-id]")

    @property
    def side_panel(self) -> Locator:
        return self.page.locator(".tab-popup")

    def ask(self, question: str) -> None:
        self.fill(self.composer, question)
        self.composer.press("Enter")

    def wait_for_answer(self, count: int = 1) -> None:
        """Wait until ``count`` answers exist and streaming has finished."""
        timeout = self.settings.chat_response_timeout_ms
        expect(self.answers).to_have_count(count, timeout=timeout)
        expect(self.answers.nth(count - 1)).not_to_have_text(re.compile(r"^\s*$"), timeout=timeout)
        expect(self.responding).to_have_count(0, timeout=timeout)
        expect(self.composer).to_be_enabled(timeout=timeout)

    def expect_conversation_url(self) -> None:
        expect(self.page).to_have_url(
            re.compile(rf"/{self.settings.language}/chat/[^/?#]+"),
            timeout=self.settings.chat_response_timeout_ms,
        )


class ThumbsDownPopup(BasePage):
    @property
    def card(self) -> Locator:
        return self.page.locator(".tdp-card")

    @property
    def submit(self) -> Locator:
        return self.card.locator(".tdp-submit")

    def reason(self, name: str) -> Locator:
        return self.card.get_by_role("radio", name=name)


class ConversationSidebar(BasePage):
    @property
    def root(self) -> Locator:
        return self.page.locator(".venture-box-sidebar-container")

    @property
    def search(self) -> Locator:
        return self.page.locator('input[type="search"][aria-label="Search conversation"]')

    @property
    def rows(self) -> Locator:
        return self.root.locator('div[role="button"][title]')

    def is_expanded(self) -> bool:
        return "desktop-open" in (self.root.get_attribute("class") or "")

    def expand(self) -> None:
        if not self.is_expanded():
            self.click(self.page.get_by_role("button", name="Expand sidebar").first)
        expect(self.root).to_have_class(re.compile(r"\bdesktop-open\b"))

    def collapse(self) -> None:
        if self.is_expanded():
            self.click(self.page.get_by_role("button", name="Collapse sidebar").first)
        expect(self.root).to_have_class(re.compile(r"\bdesktop-closed\b"))

    def open_entry(self, label: str) -> None:
        """Click a rail entry (New chat, Goals and Roadmap, ...), expanded or collapsed."""
        expect(self.root).to_be_visible()
        target = self.root.get_by_role("button", name=re.compile(rf"^{re.escape(label)}", re.I))
        self.click(target.first)

    def expect_history_loaded(self) -> None:
        expect(self.root.get_by_text("Loading chat history...")).to_have_count(0, timeout=30_000)
