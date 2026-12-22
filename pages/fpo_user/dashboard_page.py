
import re

from locators.fpo_user.dashboard_locators import FPODashboardLocators
from utils.helpers import highlight_element, highlighted_element
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


class FPODashboardPage:

    def __init__(self, page):
        self.page = page

    def click_dashboard_option(self):
        dashboard_option = self.page.locator(
            FPODashboardLocators.DASHBOARD_OPTION
        )

        dashboard_option.wait_for(state="visible")
        highlight_element(dashboard_option)
        dashboard_option.click()

    def is_dashboard_displayed(self):
        self.page.wait_for_url("**/en/lms-dashboard", timeout=15000)
        return self.page.url.rstrip("/").endswith("/en/lms-dashboard")

    def verify_welcome_message(self):
        return self.frame_text_is_visible(
            FPODashboardLocators.WELCOME_MESSAGE
        )

    def verify_user_name(self):
        return self.frame_text_is_visible(
            FPODashboardLocators.USER_NAME
        )

    def wait_for_dashboard_frame(self):
        for _ in range(30):
            for frame in self.page.frames:
                if frame.url.startswith("https://lms."):
                    try:
                        frame.locator("body").wait_for(
                            state="visible",
                            timeout=500
                        )
                        return frame
                    except PlaywrightTimeoutError:
                        continue
            self.page.wait_for_timeout(500)
        return None

    def frame_text_is_visible(self, text):
        for _ in range(20):
            frame = self.wait_for_dashboard_frame()
            if frame is None:
                return False
            for locator in frame.get_by_text(text, exact=False).all():
                if locator.is_visible():
                    with highlighted_element(locator):
                        return locator.is_visible()
            self.page.wait_for_timeout(500)
        return False

    def click_frame_text(self, text):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            raise AssertionError("Dashboard LMS frame was not loaded")
        for _ in range(20):
            for locator in frame.get_by_text(text, exact=False).all():
                if locator.is_visible():
                    highlight_element(locator)
                    locator.click()
                    return
            self.page.wait_for_timeout(500)
        raise AssertionError(f"Visible dashboard text {text!r} was not found")

    def open_dashboard_topic(self, topic_name):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            raise AssertionError("Dashboard LMS frame was not loaded")
        topic_link = frame.locator("a.nav-link").filter(has_text=topic_name)
        topic_link.first.wait_for(state="visible", timeout=10000)
        topic_url = topic_link.first.get_attribute("href")
        highlight_element(topic_link.first)
        topic_link.first.click()
        if topic_url:
            frame.wait_for_url(
                topic_url,
                wait_until="domcontentloaded",
                timeout=15000
            )
        active_topic = frame.locator("a.nav-link.active").filter(
            has_text=topic_name
        )
        active_topic.wait_for(state="visible", timeout=15000)
        with highlighted_element(active_topic.first):
            return active_topic.first.is_visible()

    def click_zoom_meeting(self, meeting_title):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            raise AssertionError("Dashboard LMS frame was not loaded")
        meeting_link = frame.locator(
            "a[href*='/mod/zoom/view.php']"
        ).filter(has_text=meeting_title)
        meeting_link.wait_for(state="visible", timeout=10000)
        meeting_url = meeting_link.get_attribute("href")
        highlight_element(meeting_link.first)
        meeting_link.first.click()
        if meeting_url:
            frame.wait_for_url(
                meeting_url,
                wait_until="domcontentloaded",
                timeout=30000
            )

    def click_latest_zoom_meeting(self):
        self.click_zoom_meeting(FPODashboardLocators.LATEST_ZOOM_MEETING)

    def verify_zoom_registration_available(self):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            return False

        register_link = frame.locator("a[href*='/mod/zoom/register.php']")
        if register_link.count() and register_link.first.is_visible():
            with highlighted_element(register_link.first):
                return register_link.first.is_visible()
        if self._verify_zoom_registered(frame):
            return True

        registration_url = self._zoom_registration_url(frame.url)
        if registration_url is None:
            return False
        frame.goto(registration_url, wait_until="domcontentloaded")
        prompt = frame.get_by_text(
            "Confirm your details to register for this meeting.",
            exact=False
        )
        submit_button = frame.locator("input[name='submitbutton']")
        prompt.wait_for(state="visible", timeout=10000)
        with highlighted_element(prompt):
            if not prompt.is_visible():
                return False
        submit_button.wait_for(state="visible", timeout=10000)
        with highlighted_element(submit_button):
            if not submit_button.is_visible():
                return False
        return True

    @staticmethod
    def _zoom_registration_url(meeting_url):
        if "/mod/zoom/view.php" not in meeting_url:
            return None
        return meeting_url.replace(
            "/mod/zoom/view.php",
            "/mod/zoom/register.php",
            1
        )

    def _verify_zoom_registered(self, frame):
        unregister_link = frame.locator("a[href*='unregister']")
        if unregister_link.count() and unregister_link.first.is_visible():
            with highlighted_element(unregister_link.first):
                return unregister_link.first.is_visible()

        registered_text = frame.get_by_text(
            re.compile(r"\b(?:registered|cancel registration)\b", re.I)
        )
        for status in registered_text.all():
            text = status.inner_text().strip().lower()
            if "not registered" in text or not status.is_visible():
                continue
            with highlighted_element(status):
                return status.is_visible()
        return False

    def register_for_zoom_meeting(self):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            return False

        if self._verify_zoom_registered(frame):
            return True

        register_link = frame.locator("a[href*='/mod/zoom/register.php']")
        if not register_link.count() or not register_link.first.is_visible():
            if "/mod/zoom/register.php" not in frame.url:
                registration_url = self._zoom_registration_url(frame.url)
                if registration_url is None:
                    body = frame.locator("body").inner_text()
                    raise AssertionError(
                        "Zoom registration is neither available nor "
                        f"confirmed. Current meeting page: {body[:1000]}"
                    )
                frame.goto(
                    registration_url,
                    wait_until="domcontentloaded"
                )
        else:
            registration_url = register_link.first.get_attribute("href")
            with highlighted_element(register_link.first):
                register_link.first.click()
            if registration_url:
                frame.wait_for_url(
                    registration_url,
                    wait_until="domcontentloaded",
                    timeout=30000
                )

        registration_prompt = frame.get_by_text(
            "Confirm your details to register for this meeting.",
            exact=False
        )
        registration_prompt.wait_for(state="visible", timeout=10000)
        submit_buttons = frame.locator(
            "form:visible input[name='submitbutton']"
        )
        submit_buttons.first.wait_for(state="visible", timeout=10000)
        with highlighted_element(submit_buttons.first):
            submit_buttons.first.click()

        meeting_url = frame.url.replace(
            "/mod/zoom/register.php",
            "/mod/zoom/view.php",
            1
        )
        frame.wait_for_url(
            meeting_url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        for _ in range(20):
            frame = self.wait_for_dashboard_frame()
            if frame is None:
                return False
            if self._verify_zoom_registered(frame):
                return True
            join_status = frame.get_by_role("alert").filter(
                has_text="You are unable to join at this time."
            )
            if join_status.count():
                status_text = join_status.first.inner_text()
                if "The meeting has not started yet." in status_text:
                    with highlighted_element(join_status.first):
                        return join_status.first.is_visible()
            self.page.wait_for_timeout(500)
        body = frame.locator("body").inner_text()
        raise AssertionError(
            "Zoom registration was not confirmed. Current meeting page: "
            f"{body[:1000]}"
        )

    def verify_zoom_not_started(self):
        frame = self.wait_for_dashboard_frame()
        if frame is None or not self.frame_text_is_visible("Not started"):
            return False
        join_actions = frame.get_by_role(
            "link",
            name=re.compile(r"\bjoin\b", re.IGNORECASE)
        ).all()
        join_actions += frame.get_by_role(
            "button",
            name=re.compile(r"\bjoin\b", re.IGNORECASE)
        ).all()
        return not any(action.is_visible() for action in join_actions)

    def verify_zoom_not_joined(self):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            return False
        leave_link = frame.locator("a[href*='leave']")
        return not any(link.is_visible() for link in leave_link.all())

    def verify_completed_zoom_details(self):
        return all(
            self.frame_text_is_visible(text)
            for text in ("Schedule", "Start Time", "Duration", "Host")
        )

    def verify_completed_zoom_activity(self):
        return (
            self.frame_text_is_visible("FPO Event-Qa test")
            and self.frame_text_is_visible("Ended:")
        )

    def verify_cohort_page(self):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            return False
        try:
            frame.get_by_text("My Cohort", exact=True).first.wait_for(
                state="visible",
                timeout=10000
            )
        except PlaywrightTimeoutError:
            return False
        cohort_title = frame.get_by_text("My Cohort", exact=True).first
        with highlighted_element(cohort_title):
            return cohort_title.is_visible()

    def verify_cohort_name(self):
        return self.frame_text_is_visible(
            FPODashboardLocators.COHORT_NAME
        )

    def verify_program_manager_details(self):
        return (
            self.frame_text_is_visible("Program manager")
            and self.frame_text_is_visible("Anil Kumble")
            and self.frame_text_is_visible("anil.kumble@as.in")
        )

    def verify_cohort_member_field(self, selector):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            return False
        fields = frame.locator(f".cohort-member-section {selector}")
        try:
            fields.first.wait_for(state="visible", timeout=10000)
        except PlaywrightTimeoutError:
            return False
        for field in fields.all():
            with highlighted_element(field):
                if not field.is_visible() or not field.inner_text().strip():
                    return False
        return True

    def verify_business_activity_completed(self):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            return False
        completion_indicator = frame.locator(
            "a[data-section-id='234'] .left-tab-check-box[aria-label='Completed']"
        )
        try:
            completion_indicator.wait_for(state="visible", timeout=10000)
        except PlaywrightTimeoutError:
            return False
        with highlighted_element(completion_indicator):
            return completion_indicator.is_visible()

    def verify_expert_meetings_booked(self):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            return False

        if not self.frame_text_is_visible(
            FPODashboardLocators.EXPERT_MEETINGS_BOOKED
        ):
            return False

        label = frame.get_by_text(
            FPODashboardLocators.EXPERT_MEETINGS_BOOKED,
            exact=True
        )
        label.first.wait_for(state="visible", timeout=10000)
        with highlighted_element(label.first):
            visible_label = label.first.is_visible()
        stat_box = label.first.locator(
            "xpath=ancestor::div[contains(concat(' ', normalize-space(@class), ' '), ' stat-box ')]"
        )
        count = stat_box.locator(
            FPODashboardLocators.EXPERT_MEETINGS_COUNT
        )
        count.wait_for(state="visible", timeout=10000)
        with highlighted_element(count):
            return (
                visible_label
                and count.is_visible()
                and bool(count.inner_text().strip())
            )

    def verify_workshops_attended(self):
        frame = self.wait_for_dashboard_frame()
        if frame is None:
            return False

        label = frame.get_by_text(
            FPODashboardLocators.WORKSHOPS_ATTENDED,
            exact=True
        )
        label.first.wait_for(state="visible", timeout=10000)
        with highlighted_element(label.first):
            visible_label = label.first.is_visible()
        stat_box = label.first.locator(
            "xpath=ancestor::div[contains(concat(' ', normalize-space(@class), ' '), ' stat-box ')]"
        )
        count = stat_box.locator(
            FPODashboardLocators.WORKSHOPS_ATTENDED_COUNT
        )
        count.wait_for(state="visible", timeout=10000)
        with highlighted_element(count):
            return (
                visible_label
                and count.is_visible()
                and bool(count.inner_text().strip())
            )
