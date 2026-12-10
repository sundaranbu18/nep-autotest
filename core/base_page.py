"""Base class for every page object.

Conventions (keep page objects consistent):
* Locators are role/label/text based (user-facing) first, ids second, CSS last.
* Page objects *act* and *expose locators*; assertions use Playwright's
  auto-retrying ``expect`` rather than ``is_visible()`` + ``assert``.
* No ``wait_for_timeout`` for synchronisation — wait on a condition instead.
"""

from __future__ import annotations

import re
from typing import Pattern, Union

from playwright.sync_api import Locator, Page, expect

from config.settings import SETTINGS
from utils.helpers import highlighted_element

UrlMatcher = Union[str, Pattern[str]]


class BasePage:
    #: Path (after the /<lang> prefix) this page lives at, e.g. "/buyers".
    PATH: str = ""

    def __init__(self, page: Page):
        self.page = page
        self.settings = SETTINGS

    # ----- navigation -----------------------------------------------------
    def open(self, path: str | None = None) -> "BasePage":
        """Navigate directly to this page (or ``path``) under the active language."""
        self.page.goto(
            self.settings.url(path if path is not None else self.PATH),
            wait_until="domcontentloaded",
        )
        return self

    def expect_path(self, path: str | None = None, timeout: int | None = None) -> None:
        """Assert the URL path is /<lang><path> (query string and trailing slash ignored)."""
        target = path if path is not None else self.PATH
        pattern = re.compile(
            rf"/{re.escape(self.settings.language)}{re.escape(target)}/?(\?.*)?$"
        )
        expect(self.page).to_have_url(
            pattern, timeout=timeout or self.settings.navigation_timeout_ms
        )

    def expect_url_contains(self, fragment: str) -> None:
        expect(self.page).to_have_url(re.compile(re.escape(fragment)))

    # ----- interactions ---------------------------------------------------
    def click(self, locator: Locator) -> None:
        with highlighted_element(locator):
            locator.click()

    def fill(self, locator: Locator, value: str) -> None:
        with highlighted_element(locator):
            locator.fill(value)

    # ----- common lookups -------------------------------------------------
    def button(self, name: UrlMatcher, exact: bool = True) -> Locator:
        if isinstance(name, str):
            return self.page.get_by_role("button", name=name, exact=exact)
        return self.page.get_by_role("button", name=name)

    def heading(self, name: UrlMatcher, exact: bool = False) -> Locator:
        if isinstance(name, str):
            return self.page.get_by_role("heading", name=name, exact=exact)
        return self.page.get_by_role("heading", name=name)

    def text(self, value: UrlMatcher, exact: bool = False) -> Locator:
        if isinstance(value, str):
            return self.page.get_by_text(value, exact=exact)
        return self.page.get_by_text(value)

    def expect_visible(self, locator: Locator, timeout: int | None = None) -> None:
        with highlighted_element(locator.first):
            expect(locator.first).to_be_visible(
                timeout=timeout or self.settings.default_timeout_ms
            )

    def expect_text_visible(self, value: UrlMatcher, exact: bool = False) -> None:
        self.expect_visible(self.text(value, exact=exact))
