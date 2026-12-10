import pytest
from pytest_bdd import given, scenarios, then, when

from pages.fpo_community_network_page import FPOCommunityNetworkPage


scenarios("../features/FPO_User/FPO_CommunityNetwork_Page.feature")


@pytest.fixture
def community_network_state():
    return {}


@given("FPO user is logged in")
def community_fpo_user_is_logged_in(fpo_logged_in_page):
    return fpo_logged_in_page


@when("FPO user clicks on the Community Network menu")
def open_community_network(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).navigate_to_community_network()


@then("Community Network page should be displayed")
def community_network_page_is_displayed(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_community_network_page()


@when("FPO user opens the Explore page")
def open_explore_page(fpo_logged_in_page):
    FPOCommunityNetworkPage(fpo_logged_in_page).open_explore()


@then("community users should be displayed")
def community_users_are_displayed(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_community_users_displayed(community_network_state)


@then("each community user card should display:")
def community_user_cards_display_required_fields(
    fpo_logged_in_page,
    community_network_state,
    datatable,
):
    required_fields = [row[0].strip() for row in datatable]
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_explore_card_fields(required_fields, community_network_state)


@when("FPO user clicks View Profile for the first community user")
def open_first_community_profile(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(fpo_logged_in_page).open_profile(
        0,
        community_network_state,
    )


@when("FPO user clicks View Profile for the second community user")
def open_second_community_profile(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(fpo_logged_in_page).open_profile(
        1,
        community_network_state,
    )


@then("selected community user details should be displayed")
def selected_community_profile_is_displayed(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_selected_profile_details(community_network_state)


@when("FPO user clicks the Back button")
def return_to_explore(fpo_logged_in_page):
    FPOCommunityNetworkPage(fpo_logged_in_page).return_to_community()


@then("Explore page should be displayed")
def explore_page_is_displayed(fpo_logged_in_page):
    FPOCommunityNetworkPage(fpo_logged_in_page).verify_explore_page()


@then("Request and Connected buttons should be displayed")
def connection_buttons_are_displayed(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_connection_button_display()


@then("Request and Connected button functionality should be verified")
def connection_button_states_are_verified(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_connection_button_states()


@when("FPO user opens My Connections")
def open_my_connections(fpo_logged_in_page):
    FPOCommunityNetworkPage(fpo_logged_in_page).open_my_connections()


@then("connected community users should be displayed")
def connected_community_users_are_displayed(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_connected_users_displayed(community_network_state)


@then("FPO user should be able to view community user details")
def connected_user_details_are_visible(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_connected_user_details(community_network_state)


@when("FPO user opens the Requests Received tab")
def open_received_requests(fpo_logged_in_page):
    FPOCommunityNetworkPage(fpo_logged_in_page).open_requests_received()


@then("received connection requests should be displayed")
def received_requests_are_displayed(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_received_requests_displayed(community_network_state)


@then("received community user details should be verified")
def received_request_user_details_are_verified(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_received_user_details(community_network_state)


@when("FPO user opens the Sent tab")
def open_sent_requests(fpo_logged_in_page):
    FPOCommunityNetworkPage(fpo_logged_in_page).open_sent_requests()


@then("sent connection requests should be displayed")
def sent_requests_are_displayed(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_sent_requests_displayed(community_network_state)


@then("sent community user functionality should be verified")
def sent_request_functionality_is_verified(
    fpo_logged_in_page,
    community_network_state,
):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_sent_request_functionality(community_network_state)


@then("all requested community user card fields should be present")
def requested_community_card_fields_are_present(community_network_state):
    FPOCommunityNetworkPage.verify_required_card_fields_present(
        community_network_state
    )


@when("FPO user opens the Community Network Explore tab")
def open_community_network_explore(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).open_community_explore()


@when("FPO user connects to the designated community test profile")
def connect_to_designated_profile(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).ensure_test_profile_request()


@then("a connection request should be sent to the designated profile")
def designated_profile_request_is_sent(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_test_profile_request_sent()


@then("the designated profile should be listed as a sent request")
def designated_profile_is_in_sent(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_test_profile_in_sent()


@given("a pending request to the designated test profile exists")
def ensure_pending_designated_profile_request(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).ensure_test_profile_request()


@when("FPO user withdraws the designated profile request")
def withdraw_designated_profile_request(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).withdraw_test_profile_request()


@then("the designated profile should no longer be listed under Sent")
def designated_profile_is_removed_from_sent(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_test_profile_removed_from_sent()


@then(
    "the designated profile should be available to connect again on Explore"
)
def designated_profile_can_be_connected_again(fpo_logged_in_page):
    FPOCommunityNetworkPage(
        fpo_logged_in_page
    ).verify_test_profile_can_be_connected_again()
