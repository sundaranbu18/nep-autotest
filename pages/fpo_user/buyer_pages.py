"""Buyers listing (/buyers), buyer-crop detail (/buyers/:buyerId/:crop) and the
"Submit Connection Request" dialog. Strings from liftoff-web en.json."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from playwright.sync_api import Locator, expect

from core.base_page import BasePage

LISTING_HEADING = re.compile(r"Find a vetted BUYER", re.I)
ALL_BUYERS = re.compile(r"^All Buyers$", re.I)
COUNT_HEADING = re.compile(r"^\d+ Buyers$")
FORM_TITLE = "Submit Connection Request"
SUCCESS_TITLE = "Connection Request Submitted"
DETAIL_SECTIONS = ("MOQ", "Procurement date", "Delivery Address", "Billing Address", "Other T&Cs")


class BuyerListingPage(BasePage):
    PATH = "/buyers"

    @property
    def cards(self) -> Locator:
        # One <button> per buyer-crop; on desktop inside <ul><li>.
        return self.page.locator("li > button").filter(has_text="MOQ")

    @property
    def search(self) -> Locator:
        return self.page.get_by_placeholder("Search by buyer name")

    @property
    def results_heading(self) -> Locator:
        return self.page.get_by_role("heading", level=2).filter(
            has_text=re.compile(r"Buyers$", re.I)
        )

    def filter_group(self, name: str) -> Locator:
        return self.page.get_by_role("group", name=name)

    @property
    def filter_badge(self) -> Locator:
        return self.page.get_by_label(re.compile(r"filters? applied"))

    def expect_loaded(self) -> None:
        self.expect_visible(self.heading(LISTING_HEADING))
        expect(self.page.get_by_role("status").filter(has_text="Loading buyers")).to_have_count(0)

    def card_name(self, card: Locator) -> str:
        return card.inner_text().splitlines()[0].strip()

    def first_card_name(self) -> str:
        self.expect_visible(self.cards)
        return self.card_name(self.cards.first)

    def search_for(self, text: str) -> None:
        self.fill(self.search, text)

    def clear_search(self) -> None:
        self.click(self.page.get_by_role("button", name="Clear search"))

    def tick_first_option(self, group: str) -> str:
        checkbox = self.filter_group(group).get_by_role("checkbox").first
        label = checkbox.locator("xpath=ancestor::label[1]").inner_text().strip()
        self.click(checkbox)
        expect(checkbox).to_have_attribute("aria-checked", "true")
        return label

    def open_card(self, card: Locator) -> str:
        name = self.card_name(card)
        self.click(card)
        return name


class BuyerDetailPage(BasePage):
    @property
    def title(self) -> Locator:
        return self.page.get_by_role("heading", level=1)

    @property
    def send_request_button(self) -> Locator:
        return self.page.get_by_role("button", name="Send connection request")

    @property
    def contact_card(self) -> Locator:
        return self.page.locator('section[aria-label="Buyer contact"]')

    def expect_loaded(self) -> None:
        self.expect_visible(self.title)
        expect(self.page.get_by_role("status").filter(has_text="Loading buyers")).to_have_count(0)

    def expect_sections(self) -> None:
        for section in DETAIL_SECTIONS:
            self.expect_visible(self.page.get_by_text(section, exact=True))


class BuyerConnectForm(BasePage):
    @property
    def dialog(self) -> Locator:
        return self.page.get_by_role("dialog", name=FORM_TITLE)

    @property
    def crop(self) -> Locator:
        return self.dialog.get_by_label("Crop Name & Variety")

    @property
    def quantity(self) -> Locator:
        return self.dialog.get_by_label("Available Qty (in kg/quintal/ton)")

    @property
    def available_from(self) -> Locator:
        return self.dialog.get_by_label("Available From")

    @property
    def additional_info(self) -> Locator:
        return self.dialog.get_by_label("Additional Information (optional)")

    @property
    def photo_input(self) -> Locator:
        return self.dialog.locator('input[type="file"]')

    @property
    def errors(self) -> Locator:
        return self.dialog.get_by_role("alert")

    def submit(self) -> None:
        self.click(self.dialog.get_by_role("button", name=FORM_TITLE, exact=True))

    def close(self) -> None:
        self.click(self.dialog.get_by_role("button", name="Close"))
        expect(self.dialog).to_be_hidden()

    def choose_today(self) -> None:
        self.fill(self.available_from, date.today().isoformat())

    def attach(self, file: Path) -> None:
        self.photo_input.set_input_files(str(file))
