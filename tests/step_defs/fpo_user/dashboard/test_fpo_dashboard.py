from pytest_bdd import given, scenarios, then, when
from pages.fpo_user.dashboard_page import FPODashboardPage
from locators.fpo_user.dashboard_locators import FPODashboardLocators

scenarios("fpo_user/dashboard/fpo_dashboard.feature")


@given("FPO user is the Home page")
def fpo_user_is_on_home_page(fpo_logged_in_page):
    fpo_logged_in_page.wait_for_url("**/en/home", timeout=15000)
    return fpo_logged_in_page


@when("FPO user clicks the profile icon")
def click_profile_icon(fpo_logged_in_page):
    fpo_logged_in_page.locator("button.profile_container").click()

# TC_001 - Verify FPO Dashboard page is displayed
@when("FPO user clicks the Dashboard option")
def click_dashboard_option(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    dashboard.click_dashboard_option()


@then("FPO Dashboard page should be displayed")
def verify_dashboard_displayed(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.is_dashboard_displayed(), (
        "FPO Dashboard page is not displayed"
    )


# TC_002 - Verify Dashboard welcome message and user name   
@then("Dashboard should display the welcome message")
def verify_dashboard_welcome_message(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)

    assert dashboard.verify_welcome_message(), \
        "Dashboard welcome message is not displayed"


@then("logged-in FPO user name should be displayed")
def verify_logged_in_user_name(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)

    assert dashboard.verify_user_name(), \
        "Logged-in FPO user name is not displayed"


# TC_003 - Verify FPO cohort name is displayed
@then("FPO cohort name should be displayed")
def verify_fpo_cohort_name(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)

    assert dashboard.verify_cohort_name(), \
        "FPO cohort name is not displayed"


# TC_004 - Verify Expert 1-1 Meetings Booked count
@then("Expert 1-1 Meetings Booked count should be displayed")
def verify_expert_meetings_booked(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)

    assert dashboard.verify_expert_meetings_booked(), \
        "Expert 1-1 Meetings Booked count is not displayed"


@then("Workshops Attended count should be displayed")
def verify_workshops_attended(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_workshops_attended(), (
        "Workshops Attended count is not displayed"
    )


@then("all topics and sessions should be displayed in the left panel")
def verify_topics_and_sessions(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.frame_text_is_visible("FPO-Pgm(6aug)"), (
        "Topics and sessions are not displayed"
    )


@when("FPO user selects a topic from the left panel")
def select_topic(fpo_logged_in_page):
    FPODashboardPage(fpo_logged_in_page).click_frame_text("FPO-Pgm(6aug)")


@then("the corresponding topic content should be displayed")
def verify_topic_content(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.frame_text_is_visible("General"), (
        "Selected topic content is not displayed"
    )


@when("FPO user opens the FPO Events section")
def open_fpo_events(fpo_logged_in_page):
    FPODashboardPage(fpo_logged_in_page).click_frame_text("FPO Events")


@then("completed Zoom meeting activity should be displayed")
def verify_completed_zoom_activity(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_completed_zoom_activity(), (
        "Completed Zoom meeting activity is not displayed"
    )


@then("latest Zoom meeting details should be displayed")
def verify_latest_zoom_details(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    dashboard.click_latest_zoom_meeting()
    assert dashboard.frame_text_is_visible("Start Time"), (
        "Latest Zoom meeting details are not displayed"
    )


@then("FPO user should be able to register for the meeting")
def verify_zoom_registration(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_zoom_registration_available(), (
        "Registration is not available for the latest Zoom meeting"
    )


@then("upcoming Zoom meeting should not be joinable yet")
def verify_join_not_yet_available(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    dashboard.click_latest_zoom_meeting()
    assert dashboard.verify_zoom_not_started(), (
        "Upcoming Zoom meeting should show Not started and have no Join action"
    )


@then("Zoom meeting should not have a leave action before joining")
def verify_leave_not_available(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_zoom_not_joined(), (
        "Leave action is unexpectedly available before joining"
    )


@when("FPO user opens the Business Activity section")
def open_business_activity(fpo_logged_in_page):
    FPODashboardPage(fpo_logged_in_page).click_frame_text("Business activity")


@then("submitted activities should display a green completion indicator")
def verify_business_completion(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_business_activity_completed(), (
        "Business activity completion status is not displayed"
    )


@when("FPO user clicks the My Cohort option")
def click_my_cohort(fpo_logged_in_page):
    FPODashboardPage(fpo_logged_in_page).click_frame_text("My Cohort")


@then("FPO My Cohort page should be displayed")
def verify_cohort_page(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_cohort_page(), "My Cohort page is not displayed"


@then("cohort name and details should be displayed")
def verify_cohort_details(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_cohort_name(), "Cohort details are not displayed"


@then("Program Manager details should be displayed")
def verify_program_manager(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_program_manager_details(), (
        "Program Manager details are not displayed"
    )


@then("cohort member names should be displayed")
def verify_cohort_member_names(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_cohort_member_field(".cohort-member"), (
        "Cohort member names are not displayed"
    )


@then("cohort member locations should be displayed")
def verify_cohort_member_locations(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_cohort_member_field(".member-city"), (
        "Cohort member locations are not displayed"
    )


@then("cohort member company names should be displayed")
def verify_cohort_member_companies(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_cohort_member_field(".company-type"), (
        "Cohort member company names are not displayed"
    )


@then("cohort member email addresses should be displayed")
def verify_cohort_member_emails(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    assert dashboard.verify_cohort_member_field(".memberemail"), (
        "Cohort member email addresses are not displayed"
    )


@when("FPO user navigates back to Dashboard")
def navigate_back_to_dashboard(fpo_logged_in_page):
    dashboard = FPODashboardPage(fpo_logged_in_page)
    dashboard.click_frame_text("Dashboard")
    assert dashboard.is_dashboard_displayed()
    assert dashboard.frame_text_is_visible(
        FPODashboardLocators.WELCOME_MESSAGE
    ), "Dashboard content was not restored"