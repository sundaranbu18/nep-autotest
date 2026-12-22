"""Service Providers directory (/service-providers) and provider profile
(/service-providers/:profileId) with its "Request connect" form."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, expect

from core.base_page import BasePage
from locators.institute_user.service_provider_locators import ServiceProviderLocators as L

TIMELINE_OPTION = "1 to 3 months"


class ServiceProvidersPage(BasePage):
    PATH = "/service-providers"

    @property
    def rows(self) -> Locator:
        """Accordion row headers: <button aria-expanded> elements in the results."""
        return self.page.locator(L.ROW_HEADERS).filter(
            has_not_text=re.compile(r"^(Any|Category)$")
        )

    @property
    def search(self) -> Locator:
        return self.page.get_by_placeholder(L.SEARCH)

    @property
    def load_more(self) -> Locator:
        return self.page.get_by_role("button", name=L.LOAD_MORE_BUTTON)

    def expect_loaded(self) -> None:
        self.expect_visible(self.heading(re.compile(L.HEADING, re.I)))
        expect(self.page.get_by_text(L.LOADING_MESSAGE)).to_have_count(0, timeout=30_000)

    def category_buttons(self) -> Locator:
        any_button = self.page.get_by_role("button", name=L.ANY_CATEGORY_BUTTON, exact=True)
        return any_button.locator("xpath=following-sibling::button")


class ServiceProviderProfilePage(BasePage):
    @property
    def title(self) -> Locator:
        return self.page.get_by_role("heading", level=1)

    @property
    def consent(self) -> Locator:
        return self.page.get_by_role("checkbox").first

    def fill_form(self, website: str) -> None:
        self.fill(self.page.get_by_placeholder(L.BUSINESS_NAME_FIELD), "QA Automation Venture")
        self.fill(self.page.get_by_placeholder(L.CITY_FIELD), "Bengaluru")
        self.fill(self.page.get_by_placeholder(L.WEBSITE_FIELD), website)
        self.fill(
            self.page.get_by_placeholder(L.REQUIREMENT_FIELD),
            "Automated end-to-end test request. Please ignore.",
        )
        self.click(self.page.get_by_text(L.TIMELINE_DROPDOWN, exact=True))
        self.click(self.page.get_by_text(TIMELINE_OPTION, exact=True))
