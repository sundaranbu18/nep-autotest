
from playwright.sync_api import Page, expect


class BasePage:

    def __init__(self, page: Page):
        self.page = page

    # Navigate to application
    def navigate(self, url: str):
        self.page.goto(url)

    # Click an element
    def click(self, locator: str):
        self.page.locator(locator).click()

    # Enter text into input fields
    def enter_text(self, locator: str, value: str):
        self.page.locator(locator).fill(value)

    # Retrieve element text
    def get_text(self, locator: str):
        return self.page.locator(locator).inner_text()

    # Check element visibility
    def is_visible(self, locator: str):
        return self.page.locator(locator).is_visible()

    # Wait until element is visible
    def wait_for_element(self, locator: str):
        self.page.locator(locator).wait_for(
            state="visible",
            timeout=10000
        )

    # Verify element is visible
    def verify_visible(self, locator: str):
        expect(self.page.locator(locator)).to_be_visible()
