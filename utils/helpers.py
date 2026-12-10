from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import Locator, Page

from config.settings import ROOT_DIR, SETTINGS

SCREENSHOT_DIR = ROOT_DIR / "reports" / "screenshots"


def capture_screenshot(page: Page, test_name: str) -> Path:
    """Capture a full-page screenshot into reports/screenshots."""
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = "".join(c if c.isalnum() or c in "-_." else "_" for c in test_name)
    screenshot_path = SCREENSHOT_DIR / f"{safe_name}.png"
    page.screenshot(path=str(screenshot_path), full_page=True)
    return screenshot_path


def highlight_element(locator: Locator) -> None:
    with highlighted_element(locator):
        pass


@contextmanager
def highlighted_element(locator: Locator):
    """Outline ``locator`` while the block runs.

    Purely a demo/debug aid: it is a no-op unless NEP_HIGHLIGHT=true, so it
    never slows down or destabilises CI runs.
    """
    if not SETTINGS.highlight:
        yield
        return

    locator.scroll_into_view_if_needed()
    original_styles = locator.evaluate(
        """element => ({
            outline: element.style.outline,
            backgroundColor: element.style.backgroundColor,
            transition: element.style.transition
        })"""
    )
    locator.evaluate(
        """element => {
            element.style.outline = '3px solid red';
            element.style.backgroundColor = '#fff3a3';
            element.style.transition = 'all 0.3s ease';
        }"""
    )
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
                original_styles,
            )
