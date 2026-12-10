import re
import sys

import pytest
from playwright.sync_api import expect
from pytest_bdd import given, scenarios, then, when
from pages.fpo_dashboard_page import FPODashboardPage
from pages.fpo_login_page import LoginPage
from locators.fpo_dashboard_locators import FPODashboardLocators
from test_data.fpo_test_data import (
    FPO_INVALID_OTP,
    FPO_MOBILE_NUMBER,
    FPO_VALID_OTP,
)
from utils.helpers import highlight_element, highlighted_element

scenarios("../features/FPO_User/FPO_MyProfile_Page.feature")


@pytest.fixture
def fpo_logged_in_page(app_page):
    login = LoginPage(app_page)
    login.enter_phone_number(FPO_MOBILE_NUMBER)
    login.click_terms_checkbox()
    login.click_send_otp()

    login.enter_otp(FPO_INVALID_OTP)
    login.click_verify_otp()
    invalid_otp_alert = app_page.get_by_role("alert")
    with highlighted_element(invalid_otp_alert):
        expect(invalid_otp_alert).to_have_text(
            "Invalid OTP. Please try again",
            timeout=10000
        )
    expect(app_page).to_have_url(re.compile(r"/en/login/?$"))
    login.close_otp_dialog()

    login.click_send_otp()
    expect(app_page.get_by_role("dialog")).to_be_visible()
    login.enter_otp(FPO_VALID_OTP)
    login.click_verify_otp()
    assert login.is_login_successful(), "FPO login failed after valid OTP"
    app_page.wait_for_url("**/en/home", timeout=15000)
    yield app_page

    if sys.stdin.isatty():
        try:
            input("Flow completed. Press ENTER to close the browser...")
        except EOFError:
            print("No interactive input is available; closing the browser.")


def _save_profile(page):
    success_message = page.get_by_text(
        "Profile updated successfully!",
        exact=True
    )

    if success_message.is_visible():
        expect(success_message).to_be_hidden()

    save_button = page.get_by_role("button", name="Save Profile")
    save_button.wait_for(state="visible")

    highlight_element(save_button)
    save_button.click()

    with highlighted_element(success_message):
        expect(success_message).to_be_visible()


def _open_my_profile(page):
    profile_heading = page.get_by_role("heading", name="My Profile")
    if profile_heading.is_visible():
        return

    my_profile_option = page.get_by_text("My Profile", exact=True)
    if not my_profile_option.is_visible():
        profile_icon = page.locator("button.profile_container")
        profile_icon.wait_for(state="visible")
        highlight_element(profile_icon)
        profile_icon.click()

    my_profile_option.wait_for(state="visible")
    highlight_element(my_profile_option)
    my_profile_option.click()
    expect(profile_heading).to_be_visible()


def _validate_city_options(page):
    city = page.locator('input[aria-label="State & District"]')
    original_location = city.input_value().strip()
    city_name, separator, state_name = original_location.partition(",")
    assert separator and city_name.strip() and state_name.strip(), (
        f"Expected a saved city and state, got {original_location!r}"
    )

    with highlighted_element(city):
        city.fill(city_name.strip())
        expect(city).to_have_value(city_name.strip())

    options = city.locator("xpath=../..").locator("ul")
    options.wait_for(state="visible", timeout=10000)
    with highlighted_element(options):
        suggestions = options.locator("li").all_inner_texts()
        assert suggestions, "No city or district suggestions were shown"
        assert all(
            state_name.strip() in suggestion
            for suggestion in suggestions
        ), (
            "City suggestions did not match the saved state "
            f"{state_name.strip()!r}: {suggestions!r}"
        )

    with highlighted_element(city):
        city.fill(original_location)
    expect(city).to_have_value(original_location)
    page.get_by_role("heading", name="My Profile").click()
    expect(options).to_be_hidden()


def _find_dropdown_option(options, label):
    for option in options.locator("li").all():
        option_text = option.inner_text().strip()
        option_lines = [line.strip() for line in option_text.splitlines()]
        if label == option_text or label in option_lines:
            return option

    raise AssertionError(f"Dropdown option {label!r} was not available")


def _click_dropdown_option(field, label):
    options = field.locator("xpath=..").locator("ul")
    if not options.is_visible():
        with highlighted_element(field):
            field.click()
    options.wait_for(state="visible")

    option = _find_dropdown_option(options, label)
    with highlighted_element(option):
        option.click()

    if options.is_visible():
        with highlighted_element(field):
            field.click()
    expect(options).to_be_hidden()


def _select_dropdown_option(field, label):
    _click_dropdown_option(field, label)
    with highlighted_element(field):
        expect(field).to_contain_text(label)


def _validate_revenue_options(page):
    field = page.get_by_role("button", name=re.compile(r"₹"))
    selected_range = field.inner_text().strip()
    with highlighted_element(field):
        expect(field).to_be_visible()
        field.click()

    options = field.locator("xpath=..").locator("ul")
    options.wait_for(state="visible")
    with highlighted_element(options):
        option_names = [
            option.inner_text().strip()
            for option in options.locator("li").all()
        ]
        expected_options = {
            "< ₹25L",
            "₹25L - 50L",
            "₹50L - 1 Cr",
            "₹1 Cr - 2 Cr",
            "₹2 Cr - 10 Cr",
            "> ₹10 Cr",
        }
        assert set(option_names) == expected_options, (
            f"Revenue range options were unexpected: {option_names!r}"
        )
        assert selected_range in option_names, (
            f"Selected revenue range {selected_range!r} was not available"
        )

    alternate_range = next(
        option for option in option_names
        if option != selected_range
    )
    _select_dropdown_option(field, alternate_range)
    _select_dropdown_option(field, selected_range)


def _selected_crops(field):
    return {
        crop.strip()
        for crop in field.inner_text().split(",")
        if crop.strip()
    }


def _validate_crop_options(page, field_name, selected_crop, alternate_crop):
    field = page.get_by_role("button", name=field_name)
    current_crop = field.inner_text().strip()
    if current_crop == "Select secondary crop(s)" and selected_crop == "Maize":
        _click_dropdown_option(field, selected_crop)
        with highlighted_element(field):
            expect(field).to_have_text(selected_crop)
        current_crop = field.inner_text().strip()

    assert current_crop == selected_crop, (
        f"Expected {field_name} to start as {selected_crop}, "
        f"got {current_crop!r}"
    )
    with highlighted_element(field):
        expect(field).to_have_attribute("aria-expanded", "false")
        field.click()
        expect(field).to_have_attribute("aria-expanded", "true")
        options = field.locator("xpath=..").locator("ul")
        options.wait_for(state="visible")

    with highlighted_element(options):
        option_names = [
            option.inner_text().strip().splitlines()[-1]
            for option in options.locator("li").all()
        ]
        expected_options = {
            "Maize",
            "Paddy",
            "Wheat",
            selected_crop,
            alternate_crop,
        }
        assert expected_options.issubset(option_names), (
            f"{field_name} options were incomplete: {option_names!r}"
        )
        assert selected_crop in option_names, (
            f"Selected {field_name} value {selected_crop!r} "
            "was not in its options"
        )

    _click_dropdown_option(field, alternate_crop)
    selected_crops = _selected_crops(field)
    assert selected_crops == {selected_crop, alternate_crop}, (
        f"Expected both crops after selecting {alternate_crop}, "
        f"got {selected_crops!r}"
    )

    _click_dropdown_option(field, selected_crop)
    with highlighted_element(field):
        expect(field).to_have_text(alternate_crop)

    _click_dropdown_option(field, selected_crop)
    _click_dropdown_option(field, alternate_crop)
    with highlighted_element(field):
        expect(field).to_have_text(selected_crop)


def _validate_language_options(page):
    language = page.locator("button.language-dropdown-select")
    with highlighted_element(language):
        expect(language).to_have_text("English")

    language.click()
    menu = language.locator("xpath=..").locator("ul")
    menu.wait_for(state="visible")
    with highlighted_element(menu):
        options = menu.locator("li").all_inner_texts()
        assert "English" in options
        assert "हिन्दी (Hindi)" in options

    hindi = menu.locator("li").nth(options.index("हिन्दी (Hindi)"))
    with highlighted_element(hindi):
        expect(hindi).to_have_text("हिन्दी (Hindi)")
        hindi.click()
    with highlighted_element(language):
        expect(language).to_contain_text("Hindi")

    language.click()
    english = language.locator("xpath=..").locator("ul > li").first
    with highlighted_element(english):
        expect(english).to_have_text("English")
        english.click()
    with highlighted_element(language):
        expect(language).to_have_text("English")


@given("FPO user is logged in")
def fpo_user_logged_in(fpo_logged_in_page):
    return fpo_logged_in_page


@when("FPO user clicks the profile icon")
def click_profile_icon(fpo_logged_in_page):
    profile_icon = fpo_logged_in_page.locator("button.profile_container")
    highlight_element(profile_icon)
    profile_icon.click()


@when("FPO user clicks the Dashboard option")
def click_dashboard_option(fpo_logged_in_page):
    FPODashboardPage(fpo_logged_in_page).click_dashboard_option()


@then("FPO Dashboard page should be displayed")
def dashboard_page_is_displayed(fpo_logged_in_page):
    assert FPODashboardPage(fpo_logged_in_page).is_dashboard_displayed(), (
        "FPO Dashboard page is not displayed"
    )


@then("My Profile option should be visible")
def my_profile_option_is_visible(fpo_logged_in_page):
    option = fpo_logged_in_page.get_by_text("My Profile", exact=True)
    with highlighted_element(option):
        expect(option).to_be_visible()


@when("FPO user opens My Profile")
def open_my_profile(fpo_logged_in_page):
    _open_my_profile(fpo_logged_in_page)


@then("My Profile page should be displayed")
def my_profile_page_is_displayed(fpo_logged_in_page):
    heading = fpo_logged_in_page.get_by_role("heading", name="My Profile")
    expect(heading).to_be_visible()


@then("First Name field should be validated")
def first_name_field_is_validated(fpo_logged_in_page):
    field = fpo_logged_in_page.locator("#firstName")
    with highlighted_element(field):
        expect(field).to_be_visible()
        expect(field).not_to_have_value("")
        expect(field).to_have_attribute("readonly", "")


@then("Last Name field should be validated")
def last_name_field_is_validated(fpo_logged_in_page):
    field = fpo_logged_in_page.locator("#lastName")
    with highlighted_element(field):
        expect(field).to_be_visible()
        expect(field).not_to_have_value("")
        expect(field).to_have_attribute("readonly", "")


@then("Email ID field should be validated")
def email_id_field_is_validated(fpo_logged_in_page):
    field = fpo_logged_in_page.locator(
        'input[type="email"], input[id*="email" i], '
        'input[name*="email" i], input[placeholder*="email" i]'
    )
    expect(field).to_have_count(1)
    with highlighted_element(field):
        expect(field).to_be_visible()
        email = field.input_value().strip()
        assert email and "@" in email, (
            f"Expected a populated email address, got {email!r}"
        )


@then("Country field should be validated")
def country_field_is_validated(fpo_logged_in_page):
    country = fpo_logged_in_page.get_by_role("button", name="India")
    with highlighted_element(country):
        expect(country).to_be_visible()
        expect(country).to_be_disabled()
        expect(country).to_contain_text("India")
        assert country.get_attribute("aria-haspopup") is None, (
            "The fixed country field unexpectedly exposes selectable options"
        )


@then("City options should match the selected country")
def city_options_match_selected_country(fpo_logged_in_page):
    _validate_city_options(fpo_logged_in_page)


@then("Mobile Number field should be validated")
def mobile_number_field_is_validated(fpo_logged_in_page):
    field = fpo_logged_in_page.locator(
        'input[placeholder="Enter mobile number"]'
    )
    with highlighted_element(field):
        expect(field).to_be_visible()
        expect(field).to_have_value(FPO_MOBILE_NUMBER)
        expect(field).to_have_attribute("readonly", "")


@then(
    "Revenue Range should switch to another option and restore its existing value"
)
def revenue_range_options_are_validated(fpo_logged_in_page):
    _validate_revenue_options(fpo_logged_in_page)


@when("FPO Name is switched between Potato business to Food Business")
def fpo_name_is_updated_and_validated(fpo_logged_in_page):
    company_name = fpo_logged_in_page.locator("#companyName")
    with highlighted_element(company_name):
        for value in ("Potato Business", "Food Business"):
            expect(company_name).to_be_visible()
            company_name.fill(value)
            expect(company_name).to_have_value(value)


@then("Primary Crops should switch from Millets to Maize and back")
def primary_crop_options_are_validated(fpo_logged_in_page):
    _validate_crop_options(
        fpo_logged_in_page,
        "Primary Crop",
        "Millets",
        "Maize",
    )


@then(
    "Secondary Crops should select Maize, switch to Paddy, and back to Maize"
)
def secondary_crop_options_are_validated(fpo_logged_in_page):
    _validate_crop_options(
        fpo_logged_in_page,
        "Secondary Crop",
        "Maize",
        "Paddy",
    )


@then("Language should be changed to Hindi and restored to English")
def profile_language_is_restored_to_english(fpo_logged_in_page):
    _validate_language_options(fpo_logged_in_page)


@when("FPO user saves the profile once")
def fpo_user_saves_profile_once(fpo_logged_in_page):
    _save_profile(fpo_logged_in_page)


@then("profile should be saved successfully")
def profile_is_saved_successfully(fpo_logged_in_page):
    language = fpo_logged_in_page.locator("button.language-dropdown-select")
    with highlighted_element(language):
        expect(language).to_have_text("English")

    fpo_logged_in_page.reload(wait_until="domcontentloaded")
    saved_language = fpo_logged_in_page.locator(
        "button.language-dropdown-select"
    )
    with highlighted_element(saved_language):
        expect(saved_language).to_have_text("English")


@when("FPO user returns to the Home page")
def return_to_home_page(fpo_logged_in_page):
    home_button = fpo_logged_in_page.get_by_role("button", name="Home")
    home_button.wait_for(state="visible")
    highlight_element(home_button)
    home_button.click()


@then("FPO user should be on the Home page")
def fpo_user_is_on_home_page(fpo_logged_in_page):
    expect(fpo_logged_in_page).to_have_url(re.compile(r"/en/home/?$"))
    profile_icon = fpo_logged_in_page.locator("button.profile_container")
    with highlighted_element(profile_icon):
        expect(profile_icon).to_be_visible()


@then("Dashboard should display the welcome message")
def dashboard_welcome_message_is_displayed(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_welcome_message(), (
        "Dashboard welcome message is not displayed"
    )


@then("FPO user name should be displayed")
def logged_in_fpo_user_name_is_displayed(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_user_name(), (
        "Logged-in FPO user name is not displayed"
    )


@then("all Dashboard flow validations should pass in this session")
def all_dashboard_validations_in_one_session(fpo_logged_in_page):
    page = fpo_logged_in_page
    dashboard = FPODashboardPage(page)

    assert dashboard.is_dashboard_displayed()
    assert dashboard.verify_cohort_name()
    assert dashboard.verify_expert_meetings_booked()
    assert dashboard.verify_workshops_attended()

    topic_content = (
        ("General", "Announcements"),
        ("FPO Events", "FPO Event-Qa test"),
        ("business activity", "business activity-AS1"),
        ("Course activity check", "Zoom webinar"),
        ("New section", "New section"),
    )
    for topic_name, content in topic_content:
        assert dashboard.open_dashboard_topic(topic_name), (
            f"Dashboard topic {topic_name!r} did not become active"
        )
        assert dashboard.frame_text_is_visible(content), (
            f"Expected content {content!r} was not shown in {topic_name!r}"
        )

    dashboard.open_dashboard_topic("FPO Events")
    assert dashboard.verify_completed_zoom_activity()
    dashboard.click_zoom_meeting("FPO Event-Qa test")
    assert dashboard.verify_completed_zoom_details()

    dashboard.open_dashboard_topic("FPO Events")
    assert dashboard.frame_text_is_visible(
        FPODashboardLocators.LATEST_ZOOM_MEETING
    )
    dashboard.click_latest_zoom_meeting()
    assert dashboard.frame_text_is_visible("Start Time")
    assert dashboard.verify_zoom_registration_available()
    assert dashboard.register_for_zoom_meeting()
    assert dashboard.verify_zoom_not_started()
    assert dashboard.verify_zoom_not_joined()

    dashboard.open_dashboard_topic("business activity")
    assert dashboard.frame_text_is_visible("business activity-AS1")
    assert dashboard.frame_text_is_visible("Assignment")
    assert dashboard.frame_text_is_visible("Opened:")
    assert dashboard.frame_text_is_visible("Due:")
    assert dashboard.verify_business_activity_completed()

    dashboard.click_frame_text("My Cohort")
    assert dashboard.verify_cohort_page()
    assert dashboard.verify_cohort_name()
    assert dashboard.verify_program_manager_details()
    for selector in (
        ".cohort-member",
        ".member-city",
        ".company-type",
        ".memberemail",
    ):
        assert dashboard.verify_cohort_member_field(selector), (
            f"Cohort member field {selector} is not displayed"
        )

    dashboard.click_frame_text("Dashboard")
    assert dashboard.frame_text_is_visible(
        FPODashboardLocators.WELCOME_MESSAGE
    )
    assert dashboard.verify_user_name()

    home_button = fpo_logged_in_page.get_by_role("button", name="Home")
    highlight_element(home_button)
    home_button.click()
    expect(fpo_logged_in_page).to_have_url(re.compile(r"/en/home/?$"))
    profile_icon = fpo_logged_in_page.locator("button.profile_container")
    with highlighted_element(profile_icon):
        expect(profile_icon).to_be_visible()
