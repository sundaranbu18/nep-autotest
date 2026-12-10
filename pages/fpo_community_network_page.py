from playwright.sync_api import expect

from locators.fpo_community_network_locators import (
    FPOCommunityNetworkLocators as Locators,
)
from utils.helpers import highlighted_element


class FPOCommunityNetworkPage:
    def __init__(self, page):
        self.page = page

    @property
    def cards(self):
        return self.page.locator("div.bg-experts-card")

    @property
    def card_headings(self):
        return self.page.get_by_role("heading", level=3)

    def navigate_to_community_network(self):
        menu_button = self.page.get_by_role(
            "button",
            name=Locators.COMMUNITY_NETWORK_MENU,
            exact=True,
        )
        with highlighted_element(menu_button):
            menu_button.click()
        self.page.wait_for_url("**/en/community", timeout=15000)

    def verify_community_network_page(self):
        heading = self.page.get_by_role(
            "heading",
            name=Locators.COMMUNITY_NETWORK_HEADING,
            exact=True,
        )
        with highlighted_element(heading):
            expect(heading).to_be_visible()
        expect(self.page.get_by_role("tablist")).to_be_visible()

    def open_tab(self, tab_name):
        tab = self.page.get_by_role("tab", name=tab_name, exact=True)
        with highlighted_element(tab):
            tab.click()
        expect(tab).to_have_attribute("aria-selected", "true")

    def open_explore(self):
        self.open_tab(Locators.EXPLORE_TAB)

    def verify_explore_page(self):
        self.verify_community_network_page()
        expect(
            self.page.get_by_role(
                "tab",
                name=Locators.EXPLORE_TAB,
                exact=True,
            )
        ).to_have_attribute("aria-selected", "true")

    def verify_community_users_displayed(self, state):
        expect(self.card_headings.first).to_be_visible(timeout=15000)
        assert self.card_headings.count() > 0, (
            "Explore did not display any community users"
        )
        state["explore_card_count"] = self.cards.count()

    def verify_explore_card_fields(self, required_fields, state):
        supported_fields = {
            "Community User Name",
            "Company Name",
            "Location",
            "Sector",
            "Company Size",
        }
        unknown_fields = set(required_fields) - supported_fields
        assert not unknown_fields, (
            f"Unsupported community-card fields: {sorted(unknown_fields)}"
        )

        missing_fields = []
        for index in range(self.cards.count()):
            card = self.cards.nth(index)
            heading = card.get_by_role("heading", level=3)
            expect(heading).to_be_visible()
            for field in required_fields:
                if field == "Community User Name":
                    continue
                if field == "Company Name":
                    company_name_label = card.get_by_text(
                        field,
                        exact=True,
                    )
                    if company_name_label.count() == 0:
                        missing_fields.append((index + 1, field))
                    else:
                        expect(company_name_label.first).to_be_visible()
                    continue

                label = (
                    "Company size"
                    if field == "Company Size"
                    else field
                )
                if card.get_by_text(label, exact=True).count() == 0:
                    missing_fields.append((index + 1, field))
                else:
                    expect(
                        card.get_by_text(label, exact=True).first
                    ).to_be_visible()

        state["missing_explore_card_fields"] = missing_fields

    def open_profile(self, index, state):
        card = self.cards.nth(index)
        name = card.get_by_role("heading", level=3).inner_text().strip()
        view_profile = card.get_by_role(
            "button",
            name=Locators.PROFILE_BUTTON,
            exact=True,
        )
        with highlighted_element(view_profile):
            view_profile.click()

        profile_heading = self.page.get_by_role(
            "heading",
            name=name,
            exact=True,
        )
        expect(profile_heading).to_be_visible()
        state["selected_profile_name"] = name

    def verify_selected_profile_details(self, state):
        name = state.get("selected_profile_name")
        assert name, "No community profile was selected"
        expect(
            self.page.get_by_role("heading", name=name, exact=True)
        ).to_be_visible()

        for section in (
            "Company Details",
            "Company Name",
            "Sector",
            "Company size",
            "Website",
            "Date of Joining the Program",
            "Company Type",
            "About the Company",
            "Customers & Suppliers",
            "Program Enrolled in",
        ):
            expect(
                self.page.get_by_text(section, exact=True).first
            ).to_be_visible()

    def return_to_community(self):
        back_button = self.page.get_by_role(
            "button",
            name=Locators.BACK_TO_COMMUNITY,
            exact=True,
        )
        with highlighted_element(back_button):
            back_button.click()
        self.verify_explore_page()

    def verify_connection_button_display(self):
        connect_button = self.page.get_by_role(
            "button",
            name=Locators.CONNECT_BUTTON,
            exact=True,
        ).first
        connected_button = self.page.get_by_role(
            "button",
            name=Locators.CONNECTED_BUTTON,
            exact=True,
        ).first
        request_sent_button = self.page.get_by_role(
            "button",
            name=Locators.REQUEST_SENT_BUTTON,
            exact=True,
        ).first
        expect(connect_button).to_be_visible()
        expect(connected_button).to_be_visible()
        expect(request_sent_button).to_be_visible()

    def verify_connection_button_states(self):
        connect_buttons = self.page.get_by_role(
            "button",
            name=Locators.CONNECT_BUTTON,
            exact=True,
        ).all()
        connected_buttons = self.page.get_by_role(
            "button",
            name=Locators.CONNECTED_BUTTON,
            exact=True,
        ).all()
        request_sent_buttons = self.page.get_by_role(
            "button",
            name=Locators.REQUEST_SENT_BUTTON,
            exact=True,
        ).all()

        assert connect_buttons, "No Connect now action was available"
        assert connected_buttons, "No Connected state was displayed"
        assert request_sent_buttons, "No Request sent state was displayed"
        assert all(button.is_enabled() for button in connect_buttons), (
            "A Connect now action was unexpectedly disabled"
        )
        assert all(button.is_disabled() for button in connected_buttons), (
            "A Connected status button should be disabled"
        )
        assert all(button.is_disabled() for button in request_sent_buttons), (
            "A Request sent status button should be disabled"
        )

    def open_my_connections(self):
        self.open_tab(Locators.MY_CONNECTIONS_TAB)

    def verify_connected_users_displayed(self, state):
        headings = self.card_headings
        if headings.count() == 0:
            expect(
                self.page.get_by_text(Locators.EMPTY_STATE, exact=True)
            ).to_be_visible()
            state["connections_empty"] = True
            return
        expect(headings.first).to_be_visible()
        state["connections_empty"] = False

    def verify_connected_user_details(self, state):
        if state.get("connections_empty"):
            expect(
                self.page.get_by_text(Locators.EMPTY_STATE, exact=True)
            ).to_be_visible()
            return

        for card in self.cards.all():
            expect(card.get_by_role("heading", level=3)).to_be_visible()
            expect(card.get_by_text("Location", exact=True)).to_be_visible()
            expect(
                card.get_by_text("Company size", exact=True)
            ).to_be_visible()
            expect(
                card.get_by_role("button", name="Copy", exact=True)
            ).to_have_count(2)

    def open_requests_received(self):
        self.open_tab(Locators.REQUESTS_RECEIVED_TAB)

    def verify_received_requests_displayed(self, state):
        if self.card_headings.count() == 0:
            expect(
                self.page.get_by_text(Locators.EMPTY_STATE, exact=True)
            ).to_be_visible()
            state["received_requests_empty"] = True
            return
        expect(self.card_headings.first).to_be_visible()
        state["received_requests_empty"] = False

    def verify_received_user_details(self, state):
        if state.get("received_requests_empty"):
            expect(
                self.page.get_by_text(Locators.EMPTY_STATE, exact=True)
            ).to_be_visible()
            return

        for card in self.cards.all():
            expect(card.get_by_role("heading", level=3)).to_be_visible()
            expect(card.get_by_text("Location", exact=True)).to_be_visible()
            expect(
                card.get_by_text("Company size", exact=True)
            ).to_be_visible()

    def open_sent_requests(self):
        self.open_tab(Locators.SENT_TAB)

    def verify_sent_requests_displayed(self, state):
        if self.card_headings.count() == 0:
            expect(
                self.page.get_by_text(Locators.EMPTY_STATE, exact=True)
            ).to_be_visible()
            state["sent_requests_empty"] = True
            return
        expect(self.card_headings.first).to_be_visible()
        state["sent_requests_empty"] = False

    def verify_sent_request_functionality(self, state):
        if state.get("sent_requests_empty"):
            expect(
                self.page.get_by_text(Locators.EMPTY_STATE, exact=True)
            ).to_be_visible()
            return

        request_sent = self.page.get_by_role(
            "button",
            name=Locators.REQUEST_SENT_BUTTON,
            exact=True,
        )
        expect(request_sent.first).to_be_visible()
        assert all(button.is_disabled() for button in request_sent.all()), (
            "A Request sent status button should be disabled"
        )
        for card in self.cards.all():
            expect(
                card.get_by_text(
                    "You have sent the request",
                    exact=True,
                )
            ).to_be_visible()
            expect(
                card.get_by_role("button", name="Withdraw", exact=True)
            ).to_be_visible()

    def open_community_explore(self):
        if not self.page.url.split("?")[0].rstrip("/").endswith(
            "/en/community"
        ):
            self.navigate_to_community_network()
        self.open_explore()

    def _designated_test_profile_card(self):
        heading = self.page.get_by_role(
            "heading",
            name=Locators.TEST_CONNECTION_PROFILE,
            exact=True,
        )
        return self.cards.filter(has=heading)

    def ensure_test_profile_request(self):
        self.open_community_explore()
        card = self._designated_test_profile_card()
        expect(card).to_have_count(1)

        connect_button = card.get_by_role(
            "button",
            name=Locators.CONNECT_BUTTON,
            exact=True,
        )
        request_sent_button = card.get_by_role(
            "button",
            name=Locators.REQUEST_SENT_BUTTON,
            exact=True,
        )

        if connect_button.count():
            with highlighted_element(connect_button):
                connect_button.click()
            expect(request_sent_button).to_be_visible()
        elif request_sent_button.count():
            expect(request_sent_button).to_be_visible()
        else:
            raise AssertionError(
                "The designated test profile is neither connectable nor "
                "marked as a sent request"
            )

    def verify_test_profile_request_sent(self):
        card = self._designated_test_profile_card()
        expect(card).to_have_count(1)
        expect(
            card.get_by_role(
                "button",
                name=Locators.REQUEST_SENT_BUTTON,
                exact=True,
            )
        ).to_be_disabled()

    def verify_test_profile_in_sent(self):
        card = self._designated_test_profile_card()
        expect(card).to_have_count(1)
        expect(
            card.get_by_text("You have sent the request", exact=True)
        ).to_be_visible()
        withdraw_button = card.get_by_role(
            "button",
            name="Withdraw",
            exact=True,
        )
        with highlighted_element(withdraw_button):
            expect(withdraw_button).to_be_enabled()

    def withdraw_test_profile_request(self):
        card = self._designated_test_profile_card()
        expect(card).to_have_count(1)
        withdraw_button = card.get_by_role(
            "button",
            name="Withdraw",
            exact=True,
        )
        with highlighted_element(withdraw_button):
            withdraw_button.click()
        expect(card).to_have_count(0)

    def verify_test_profile_removed_from_sent(self):
        expect(self._designated_test_profile_card()).to_have_count(0)

    def verify_test_profile_can_be_connected_again(self):
        self.open_tab(Locators.EXPLORE_TAB)
        self.page.reload(wait_until="domcontentloaded")
        self.verify_community_network_page()
        card = self._designated_test_profile_card()
        expect(card).to_have_count(1)
        expect(
            card.get_by_role(
                "button",
                name=Locators.CONNECT_BUTTON,
                exact=True,
            )
        ).to_be_enabled()
        expect(
            card.get_by_role(
                "button",
                name=Locators.REQUEST_SENT_BUTTON,
                exact=True,
            )
        ).to_have_count(0)

    @staticmethod
    def verify_required_card_fields_present(state):
        missing_fields = state.get("missing_explore_card_fields", [])
        assert not missing_fields, (
            "Explore cards were missing requested fields: "
            f"{missing_fields!r}"
        )
