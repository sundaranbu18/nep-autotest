"""Community listing (/community?tab=...) and founder profile
(/community/profile/:userId). Strings from liftoff-web en.json."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, expect

from core.base_page import BasePage

CARD = "div.bg-experts-card"
TABS = {
    "Explore": "explore",
    "My Connections": "connections",
    "Requests received": "received",
    "Sent": "sent",
}


class CommunityPage(BasePage):
    PATH = "/community"

    def tab(self, name: str) -> Locator:
        # "Requests received" carries a count badge in its accessible name.
        return self.page.get_by_role("tablist").get_by_role(
            "tab", name=re.compile(rf"^{re.escape(name)}\d*$")
        )

    @property
    def cards(self) -> Locator:
        """Founder cards. The empty state reuses the card class, so only
        containers with a founder name heading count."""
        return self.page.locator(CARD).filter(has=self.page.get_by_role("heading", level=3))

    @staticmethod
    def card_name(card: Locator) -> str:
        return card.get_by_role("heading", level=3).inner_text().strip()

    @property
    def search(self) -> Locator:
        return self.page.get_by_placeholder("Search by founder name or venture name")

    def filter(self, name: str) -> Locator:
        return self.page.get_by_role("button", name=name, exact=True)

    def expect_loaded(self) -> None:
        self.expect_visible(self.heading("Community Network"))
        expect(self.page.get_by_text("Loading founders...")).to_have_count(0, timeout=30_000)

    def select_tab(self, name: str) -> None:
        self.click(self.tab(name))
        expect(self.tab(name)).to_have_attribute("aria-selected", "true")

    def card_for(self, founder: str) -> Locator:
        return self.cards.filter(
            has=self.page.get_by_role("heading", level=3, name=founder, exact=True)
        )

    def pick_first_option(self, filter_name: str) -> str | None:
        trigger = self.filter(filter_name)
        self.click(trigger)
        option = self.page.get_by_role("listbox").get_by_role("option").filter(
            has_not_text=re.compile(r"^All ")
        ).first
        if not option.count():
            return None
        label = option.inner_text().strip()
        self.click(option)
        return label

    def reset_filter(self, filter_name: str) -> None:
        self.click(self.filter(filter_name))
        # The reset row ("All States") is a plain button above the options.
        self.click(
            self.page.get_by_role("listbox").get_by_text(re.compile(r"^All ", re.I)).first
        )


class CommunityProfilePage(BasePage):
    @property
    def name(self) -> Locator:
        return self.page.get_by_role("heading", level=2).first

    @property
    def back(self) -> Locator:
        return self.page.get_by_role("button", name="Back to Community")
