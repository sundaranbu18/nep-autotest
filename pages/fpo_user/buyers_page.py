import re
from datetime import date
from pathlib import Path

from playwright.sync_api import expect

from locators.fpo_user.buyers_locators import BuyersLocators
from utils.helpers import highlighted_element


class FPOBuyersPage:
    def __init__(self, page):
        self.page = page

    @property
    def buyer_cards(self):
        return self.page.get_by_role("list").locator("li > button")

    @property
    def buyer_buttons(self):
        return self.buyer_cards

    def navigate_to_buyers(self):
        button = self.page.get_by_role(
            "button",
            name="Buyers",
            exact=True
        )
        with highlighted_element(button):
            button.click()
        self.page.wait_for_url("**/en/buyers", timeout=15000)

    def is_buyers_page_displayed(self):
        heading = self.page.get_by_role(
            "heading",
            name=BuyersLocators.BUYERS_PAGE_HEADING,
            exact=True
        )
        with highlighted_element(heading):
            expect(heading).to_be_visible()
        return True

    def get_buyer_names(self):
        return [
            button.inner_text().splitlines()[0].strip()
            for button in self.buyer_buttons.all()
        ]

    def verify_listing_details(self):
        # Cards load after the heading; wait before reading the list.
        expect(self.buyer_buttons.first).to_be_visible(timeout=30000)
        cards = self.buyer_buttons.all()
        assert cards, "No buyer cards were displayed"
        for card in cards:
            with highlighted_element(card):
                text = card.inner_text()
                lines = [line.strip() for line in text.splitlines()]
                assert lines[0], "A buyer card is missing the buyer name"
                assert any(line.startswith("MOQ") for line in lines), (
                    f"{lines[0]} is missing MOQ details"
                )
                assert any(
                    line.startswith("Procurement date") for line in lines
                ), (
                    f"{lines[0]} is missing procurement dates"
                )

    def search_buyer(self, name):
        field = self.page.locator(BuyersLocators.BUYER_SEARCH)
        with highlighted_element(field):
            field.fill(name)

    def verify_search_result(self, name):
        matching_buyer = self.buyer_cards.filter(
            has_text=re.compile(re.escape(name), re.IGNORECASE)
        )
        expect(matching_buyer.first).to_be_visible()

    def verify_search_functionality(self, name):
        search = self.page.locator(BuyersLocators.BUYER_SEARCH)
        expect(search).to_have_value(name)
        query_terms = name.casefold().split()
        names = self.get_buyer_names()
        assert names, "Searching for a buyer returned no listings"
        assert name in names, f"{name!r} was not included in the search results"
        unmatched_names = [
            buyer_name
            for buyer_name in names
            if not any(term in buyer_name.casefold() for term in query_terms)
        ]
        assert not unmatched_names, (
            "Search returned buyers that do not match any query term: "
            f"{unmatched_names!r}"
        )

    def validate_filter_checkboxes(self, state):
        search = self.page.locator(BuyersLocators.BUYER_SEARCH)
        search_query = search.input_value()
        assert search_query, "The buyer search query was not set before filters"
        search.fill("")

        show_more = self.page.get_by_role(
            "button",
            name=BuyersLocators.SHOW_MORE,
            exact=True
        )
        if show_more.is_visible():
            with highlighted_element(show_more):
                show_more.click()

        checkboxes = self.page.get_by_role("checkbox")
        checkbox_count = checkboxes.count()
        assert checkbox_count > 0, "No buyer filter checkboxes were available"

        original_count = self.buyer_cards.count()
        original_names = self.get_buyer_names()
        filter_results = []

        for index in range(checkbox_count):
            checkbox = checkboxes.nth(index)
            label = checkbox.locator("xpath=..").inner_text().strip()
            label_element = checkbox.locator("xpath=..")

            with highlighted_element(checkbox):
                checkbox.click()
            expect(checkbox).to_be_checked()

            filtered_count = self.buyer_cards.count()
            assert filtered_count < original_count, (
                f"Selecting filter {label!r} did not narrow the listings "
                f"({original_count} to {filtered_count})"
            )
            filter_results.append((label, filtered_count))

            if index < checkbox_count - 1:
                with highlighted_element(checkbox):
                    checkbox.click()
                expect(checkbox).not_to_be_checked()
                expect(self.buyer_cards).to_have_count(original_count)

        search.fill(search_query)
        state["filter_results"] = filter_results
        state["active_filter"] = filter_results[-1][0]
        state["active_filter_index"] = checkbox_count - 1
        state["search_query"] = search_query
        state["original_buyer_names"] = original_names
        state["original_buyer_count"] = original_count

    def verify_filter_results(self, state):
        assert state.get("filter_results"), (
            "No buyer filters were checked during validation"
        )
        active_filter = self.page.get_by_role("checkbox").nth(
            state["active_filter_index"]
        )
        expect(active_filter).to_be_checked()
        assert self.buyer_cards.count() <= 1, (
            "The selected filter did not reduce the searched buyer listing"
        )

    def clear_all_filters(self):
        clear_all = self.page.get_by_role(
            "button",
            name=re.compile(BuyersLocators.CLEAR_ALL, re.IGNORECASE)
        )
        with highlighted_element(clear_all):
            clear_all.click()

    def verify_filters_cleared(self):
        for checkbox in self.page.get_by_role("checkbox").all():
            expect(checkbox).not_to_be_checked()

    def clear_buyer_search(self):
        clear_search = self.page.get_by_role(
            "button",
            name="Clear search",
            exact=True
        )
        with highlighted_element(clear_search):
            clear_search.click()

    def verify_buyer_search_cleared(self):
        search = self.page.locator(BuyersLocators.BUYER_SEARCH)
        expect(search).to_have_value("")

    def verify_original_listings_restored(self, state):
        current_names = self.get_buyer_names()
        assert current_names == state["original_buyer_names"], (
            "Buyer listings were not restored after Clear All: "
            f"{current_names!r}"
        )

    def open_buyer(self, name):
        button = self.page.get_by_role(
            "button",
            name=re.compile(re.escape(name), re.IGNORECASE)
        )
        with highlighted_element(button):
            button.click()
        expect(
            self.page.get_by_role("heading", name=name, exact=True)
        ).to_be_visible()

    def verify_buyer_details(self, name, status):
        heading = self.page.get_by_role("heading", name=name, exact=True)
        with highlighted_element(heading):
            expect(heading).to_be_visible()

        status_text = (
            self.page.get_by_text("Accepted", exact=True)
            if status == "Accepted"
            else self.page.get_by_text(
                re.compile(r"(You sent a request on|Request sent)", re.I)
            )
        )
        with highlighted_element(status_text):
            expect(status_text).to_be_visible()

        for section in (
            "Pomegranate",
            "Delivery Address",
            "Billing Address",
            "Other T&Cs",
            "MOQ",
            "Procurement date",
            "Quality Parameters",
            "Payment Terms",
            "Sourcing States",
            "Pickup Feasibility Locations",
        ):
            expect(
                self.page.get_by_text(section, exact=True).first
            ).to_be_visible()

        if status == "Accepted":
            expect(
                self.page.get_by_text("Buyer contact").first
            ).to_be_visible()
            expect(
                self.page.get_by_text(
                    "Certifications and compliance requirements"
                )
            ).to_be_visible()

    def go_back_to_buyers(self):
        button = self.page.get_by_role("button", name="Back", exact=True)
        with highlighted_element(button):
            button.click()
        expect(
            self.page.get_by_role(
                "heading",
                name=BuyersLocators.BUYERS_PAGE_HEADING,
                exact=True
            )
        ).to_be_visible()

    def verify_buyer_page(self):
        return self.is_buyers_page_displayed()

    def verify_existing_request_status(self):
        status = self.page.get_by_text(
            re.compile(r"You sent a request on")
        )
        with highlighted_element(status):
            expect(status).to_be_visible()

    def open_connection_request(self):
        button = self.page.get_by_role(
            "button",
            name=re.compile(r"Send connection request", re.IGNORECASE)
        )
        with highlighted_element(button):
            button.click()
        expect(
            self.page.get_by_role(
                "dialog",
                name="Submit Connection Request"
            )
        ).to_be_visible()

    def submit_empty_connection_request(self):
        dialog = self.page.get_by_role(
            "dialog",
            name="Submit Connection Request"
        )
        button = dialog.get_by_role(
            "button",
            name="Submit Connection Request",
            exact=True
        )
        with highlighted_element(button):
            button.click()

    def verify_required_request_fields(self):
        dialog = self.page.get_by_role(
            "dialog",
            name="Submit Connection Request"
        )
        alerts = dialog.get_by_role("alert")
        expect(alerts).to_have_count(2)
        assert alerts.all_inner_texts() == [
            "This field is required",
            "This field is required",
        ], "Required field validation messages were unexpected"

    def verify_prefilled_crop_and_variety(self):
        dialog = self.page.get_by_role(
            "dialog",
            name="Submit Connection Request"
        )
        crop = dialog.get_by_role("textbox", name="Crop Name & Variety")
        with highlighted_element(crop):
            expect(crop).to_have_value(
                re.compile(r"Pomegranate.*Bhagwa", re.IGNORECASE)
            )
        assert not crop.is_editable(), (
            "The prefilled crop and variety field should remain read-only"
        )

    def enter_available_quantity(self, quantity_value):
        dialog = self.page.get_by_role(
            "dialog",
            name="Submit Connection Request"
        )
        quantity = dialog.get_by_role(
            "textbox",
            name="Available Qty (in kg/quintal/ton)"
        )
        with highlighted_element(quantity):
            quantity.fill(quantity_value)

    def select_available_from_today(self):
        dialog = self.page.get_by_role(
            "dialog",
            name="Submit Connection Request"
        )
        available_from = dialog.get_by_role("textbox", name="Available From")
        with highlighted_element(available_from):
            available_from.fill(date.today().isoformat())

    def upload_crop_image(self, sample_image):
        dialog = self.page.get_by_role(
            "dialog",
            name="Submit Connection Request"
        )
        attachment = dialog.locator('input[type="file"]')
        attachment.set_input_files(str(sample_image))

    def enter_additional_information(self, information_value):
        dialog = self.page.get_by_role(
            "dialog",
            name="Submit Connection Request"
        )
        information = dialog.get_by_role(
            "textbox",
            name="Additional Information (optional)"
        )
        with highlighted_element(information):
            information.fill(information_value)

    def verify_connection_request_values(self, sample_image):
        dialog = self.page.get_by_role(
            "dialog",
            name="Submit Connection Request"
        )
        expect(
            dialog.get_by_role("textbox", name="Crop Name & Variety")
        ).to_have_value(
            re.compile(r"Pomegranate.*Bhagwa", re.IGNORECASE)
        )
        expect(
            dialog.get_by_role(
                "textbox",
                name="Available Qty (in kg/quintal/ton)"
            )
        ).to_have_value("500 quintals")
        expect(
            dialog.get_by_role("textbox", name="Available From")
        ).to_have_value(
            date.today().isoformat()
        )
        expect(
            dialog.get_by_role(
                "textbox",
                name="Additional Information (optional)"
            )
        ).to_have_value("QA testing")

        expect(
            dialog.get_by_text(sample_image.name, exact=True)
        ).to_be_visible()
        expect(
            dialog.get_by_role("button", name="Remove photo")
        ).to_be_visible()

    def close_connection_request_without_submitting(self):
        dialog = self.page.get_by_role(
            "dialog",
            name="Submit Connection Request"
        )
        close_button = dialog.get_by_role("button", name="Close")
        with highlighted_element(close_button):
            close_button.click()
        expect(dialog).to_be_hidden()

    def navigate_to_home(self):
        home_button = self.page.get_by_role(
            "button",
            name=BuyersLocators.HOME_BUTTON,
            exact=True
        )
        with highlighted_element(home_button):
            home_button.click()
        self.page.wait_for_url("**/en/home", timeout=15000)

    def is_home_page_displayed(self):
        expect(self.page).to_have_url(re.compile(r"/en/home/?$"))
        profile_icon = self.page.locator("button.profile_container")
        with highlighted_element(profile_icon):
            expect(profile_icon).to_be_visible()
        return True


BUYER_SAMPLE_IMAGE = (
    Path(__file__).resolve().parents[2]
    / "test_data"
    / "files"
    / "sample_crop.png"
)
