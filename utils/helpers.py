
from pathlib import Path
from contextlib import contextmanager
from playwright.sync_api import Page


def capture_screenshot(page: Page, test_name: str):
    """
    Capture a screenshot and save it in the reports folder.
    """
    screenshot_folder = Path("reports/screenshots")
    screenshot_folder.mkdir(parents=True, exist_ok=True)

    screenshot_path = screenshot_folder / f"{test_name}.png"

    page.screenshot(path=str(screenshot_path), full_page=True)

    return screenshot_path

def highlight_element(locator):
    with highlighted_element(locator):
        pass


@contextmanager
def highlighted_element(locator):
    locator.scroll_into_view_if_needed()
    original_styles = locator.evaluate("""
        element => ({
            outline: element.style.outline,
            backgroundColor: element.style.backgroundColor,
            transition: element.style.transition
        })
    """)

    locator.evaluate("""
        element => {
            element.style.outline = '3px solid red';
            element.style.backgroundColor = '#fff3a3';
            element.style.transition = 'all 0.3s ease';
        }
    """)

    try:
        yield
        locator.page.wait_for_timeout(500)
    finally:
        if locator.count():
            locator.evaluate(
                """(element, styles) => {
                    element.style.outline = styles.outline;
                    element.style.backgroundColor = styles.backgroundColor;
                    element.style.transition = styles.transition;
                }""",
                original_styles
            )