import pytest
from pytest_bdd import given, scenarios, then, when

from pages.fpo_user.buyers_page import BUYER_SAMPLE_IMAGE, FPOBuyersPage


scenarios("fpo_user/buyers/fpo_buyers_journey.feature")


@pytest.fixture
def buyers_state():
    return {}


@given("FPO user is logged in")
def fpo_user_is_logged_in(fpo_logged_in_page):
    return fpo_logged_in_page


@when("FPO user navigates to the Buyers listing page")
def navigate_to_buyers(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).navigate_to_buyers()


@then("Buyers listing page should be displayed")
def buyers_listing_page_is_displayed(fpo_logged_in_page):
    assert FPOBuyersPage(fpo_logged_in_page).is_buyers_page_displayed()


@then("all buyer listing details should be displayed")
def all_buyer_listing_details_are_displayed(
    fpo_logged_in_page,
    buyers_state
):
    buyers = FPOBuyersPage(fpo_logged_in_page)
    buyers.verify_listing_details()
    buyers_state["original_buyer_names"] = buyers.get_buyer_names()
    buyers_state["original_buyer_count"] = len(
        buyers_state["original_buyer_names"]
    )


@then("the required legacy buyer records should be available")
def required_buyer_records_available(buyers_state):
    required = {"Pratibha Kaleli", "Padmananda Kaleli", "Priya K"}
    missing = required.difference(buyers_state["original_buyer_names"])
    if missing:
        pytest.skip(
            "Legacy buyer journey requires seeded records: "
            + ", ".join(sorted(missing))
        )


@when('FPO user searches for buyer "Pratibha Kaleli"')
def search_for_pratibha(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).search_buyer("Pratibha Kaleli")


@then("matching buyer details should be displayed")
def matching_buyer_details_are_displayed(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_search_result(
        "Pratibha Kaleli"
    )


@then("buyer search functionality should work correctly")
def buyer_search_functionality_works(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_search_functionality(
        "Pratibha Kaleli"
    )


@when("FPO user validates all available filter checkboxes individually")
def validate_buyer_filters(fpo_logged_in_page, buyers_state):
    FPOBuyersPage(fpo_logged_in_page).validate_filter_checkboxes(
        buyers_state
    )


@then("buyer listings should update according to selected filters")
def buyer_listings_update_for_filters(fpo_logged_in_page, buyers_state):
    FPOBuyersPage(fpo_logged_in_page).verify_filter_results(buyers_state)


@when("FPO user clicks the Clear All button")
def clear_buyer_filters(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).clear_all_filters()


@then("all selected filters should be cleared")
def buyer_filters_and_search_are_cleared(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_filters_cleared()


@when("FPO user clears buyer search criteria")
def clear_buyer_search(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).clear_buyer_search()


@then("buyer search criteria should be cleared")
def buyer_search_criteria_are_cleared(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_buyer_search_cleared()


@then("original buyer listings should be restored")
def original_buyer_listings_are_restored(
    fpo_logged_in_page,
    buyers_state
):
    FPOBuyersPage(fpo_logged_in_page).verify_original_listings_restored(
        buyers_state
    )


@when('FPO user opens accepted buyer "Padmananda Kaleli" from All Buyers')
def open_accepted_buyer(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).open_buyer("Padmananda Kaleli")


@then("all accepted buyer details should be displayed")
def accepted_buyer_details_are_displayed(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_buyer_details(
        "Padmananda Kaleli",
        "Accepted"
    )


@when("FPO user clicks the Back button")
def go_back_to_buyers(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).go_back_to_buyers()


@when('FPO user opens request-sent buyer "Pratibha Kaleli" from All Buyers')
def open_request_sent_buyer(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).open_buyer("Pratibha Kaleli")


@then("all request sent buyer details should be displayed")
def request_sent_buyer_details_are_displayed(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_buyer_details(
        "Pratibha Kaleli",
        "Request sent"
    )


@when('FPO user opens buyer "Priya K"')
def open_priya_buyer(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).open_buyer("Priya K")


@then("all Priya K buyer details should be displayed")
def priya_buyer_details_are_displayed(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_buyer_details(
        "Priya K",
        "Request sent"
    )


@then("existing connection request status should be displayed")
def existing_priya_request_is_displayed(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_existing_request_status()


@when("FPO user clicks the Send Connection Request button")
def open_priya_connection_request(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).open_connection_request()


@when(
    "FPO user clicks Submit Connection Request without entering details"
)
def submit_empty_priya_request(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).submit_empty_connection_request()


@then("mandatory field validation messages should be displayed")
def mandatory_connection_request_messages_are_displayed(
    fpo_logged_in_page
):
    FPOBuyersPage(fpo_logged_in_page).verify_required_request_fields()


@when("FPO user verifies the prefilled crop name and variety")
def verify_request_crop_and_variety(fpo_logged_in_page):
    FPOBuyersPage(
        fpo_logged_in_page
    ).verify_prefilled_crop_and_variety()


@when('FPO user enters available quantity "500" quintals')
def enter_request_quantity(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).enter_available_quantity(
        "500 quintals"
    )


@when("FPO user selects today's date in Available From")
def select_available_from_today(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).select_available_from_today()


@when("FPO user uploads a sample image attachment")
def upload_sample_crop_image(fpo_logged_in_page):
    assert BUYER_SAMPLE_IMAGE.is_file(), (
        f"Sample crop image is missing: {BUYER_SAMPLE_IMAGE}"
    )
    FPOBuyersPage(fpo_logged_in_page).upload_crop_image(
        BUYER_SAMPLE_IMAGE
    )


@when('FPO user enters additional information "QA testing"')
def enter_additional_request_information(fpo_logged_in_page):
    FPOBuyersPage(
        fpo_logged_in_page
    ).enter_additional_information("QA testing")


@then("all connection request information should be displayed correctly")
def connection_request_information_is_correct(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_connection_request_values(
        BUYER_SAMPLE_IMAGE
    )


@when("FPO user closes the connection request without submitting")
def close_connection_request_without_submission(fpo_logged_in_page):
    FPOBuyersPage(
        fpo_logged_in_page
    ).close_connection_request_without_submitting()


@then("the existing request status should remain unchanged")
def existing_request_status_remains(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).verify_existing_request_status()


@when("FPO user navigates back to the Home page")
def navigate_back_to_home(fpo_logged_in_page):
    FPOBuyersPage(fpo_logged_in_page).navigate_to_home()


@then("FPO user should be on the Home page")
def fpo_user_is_on_home_page(fpo_logged_in_page):
    assert FPOBuyersPage(fpo_logged_in_page).is_home_page_displayed()