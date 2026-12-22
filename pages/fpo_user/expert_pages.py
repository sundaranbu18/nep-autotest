"""Expert Connect (/browse-mentors), expert cards with the in-card booking
flow, and the expert profile (/mentor/:userId)."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, expect

from core.base_page import BasePage

FPO_FORM_ANSWERS = {
    "Briefly describe what your business does": "Farmer producer organisation trading pulses",
    "Enter your approximate annual sales turnover": "15 lakhs",
    "Describe the main question or problem": "Automated E2E test request, please ignore.",
    "Enter the crop name(s)": "Wheat, Millets",
}


class BrowseExpertsPage(BasePage):
    PATH = "/browse-mentors"

    @property
    def cards(self) -> Locator:
        return self.page.locator(".browse-mentors-card")

    @property
    def search(self) -> Locator:
        return self.page.get_by_placeholder("Search experts by name")

    @property
    def load_more(self) -> Locator:
        return self.page.get_by_role("button", name="Load more experts")

    def facet(self, name: str) -> Locator:
        return self.page.get_by_role("button", name=name, exact=True)

    def expect_loaded(self) -> None:
        self.expect_visible(self.heading("Experts"))
        expect(self.page.get_by_text("Loading experts...")).to_have_count(0, timeout=60_000)

    @staticmethod
    def card_name(card: Locator) -> str:
        """First non-tab line of the card's profile summary."""
        tabs = {"Profile Summary", "Request meeting"}
        for line in card.inner_text().splitlines():
            if line.strip() and line.strip() not in tabs:
                return line.strip()
        return ""


class ExpertCard(BasePage):
    """Booking flow inside one ``.expert-card-new``."""

    def __init__(self, page, card: Locator):
        super().__init__(page)
        self.card = card

    def start_request(self) -> None:
        self.click(self.card.locator("button.request-meeting-button"))
        self.expect_visible(self.card.get_by_text("Select a slot"))

    def pick_first_slot(self) -> None:
        expect(self.card.get_by_text("Loading...")).to_have_count(0, timeout=30_000)
        slot = self.card.locator("button.slot").first
        try:
            expect(slot).to_be_visible(timeout=15_000)
        except AssertionError:
            import pytest

            pytest.skip("Expert has no open slots in the next month")
        self.click(slot)
        expect(slot).to_have_class(re.compile(r"\bselected\b"))

    def fill_fpo_form(self) -> None:
        for placeholder, value in FPO_FORM_ANSWERS.items():
            self.fill(self.card.get_by_placeholder(re.compile(re.escape(placeholder))), value)
