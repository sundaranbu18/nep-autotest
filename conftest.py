
"""Root fixtures and hooks for the NEP Liftoff E2E suite.

Browser/context lifecycle is owned by pytest-playwright.

Features:
- Visible Chrome browser.
- Maximized browser window.
- 500 ms slow motion.
- Sequential test execution.
- Persona-based authentication.
- Optional browser hold after test execution.
- Allure failure screenshots.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Callable

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, expect

from config.settings import ROOT_DIR, SETTINGS
from core.auth import AuthManager
from core.viewports import DESKTOP_VIEWPORT
from utils.helpers import capture_screenshot


FEATURES_DIR = ROOT_DIR / "features"

pytest_plugins = ["core.dashboard"]


# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

expect.set_options(timeout=SETTINGS.default_timeout_ms)


def pytest_configure(config: pytest.Config) -> None:
    """Register Gherkin tags as pytest markers."""

    tag_pattern = re.compile(r"(?<!\S)@([\w-]+)")
    tags: set[str] = set()

    for feature in FEATURES_DIR.rglob("*.feature"):
        for line in feature.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("@"):
                tags.update(tag_pattern.findall(line))

    for tag in sorted(tags):
        config.addinivalue_line("markers", f"{tag}: Gherkin tag")


def pytest_addoption(parser: pytest.Parser) -> None:

    parser.addoption(
        "--keep-browser-open",
        action="store_true",
        help="Keep a signed-in browser page open after the test session.",
    )

    parser.addoption(
        "--keep-browser-persona",
        choices=tuple(SETTINGS.personas),
        default="entrepreneur",
        help="Persona to use for the final open browser page.",
    )


def pytest_report_header(config: pytest.Config) -> list[str]:

    configured = [
        key
        for key, persona in SETTINGS.personas.items()
        if persona.configured
    ]

    return [
        f"NEP env: {SETTINGS.env}  base_url: {SETTINGS.base_url}  lang: {SETTINGS.language}",
        f"Personas configured: {', '.join(configured) or 'none'}",
        f"Destructive scenarios: {'enabled' if SETTINGS.allow_destructive else 'skipped'}",
        "Browser mode: Chrome headed and maximized",
        "Slow motion: 500 ms",
    ]


# --------------------------------------------------------------------------
# Shared account journeys
# --------------------------------------------------------------------------

SHARED_ACCOUNT_JOURNEYS = (
    "fpo_user/dashboard/test_fpo_dashboard.py",
    "fpo_user/buyers/test_fpo_buyers.py",
    "fpo_user/buyers/test_buyers.py",
    "fpo_user/profile/test_fpo_my_profile.py",
    "fpo_user/community/test_fpo_community_network.py",
    "fpo_user/community/test_community.py",
    "fpo_user/profile/test_my_profile.py",
)


def pytest_collection_modifyitems(
    config: pytest.Config,
    items: list[pytest.Item],
) -> None:

    known_issue = pytest.mark.xfail(
        reason="Known app defect, see the comment above the scenario",
        strict=False,
    )

    for item in items:

        if "known_issue" in item.keywords:
            item.add_marker(known_issue)

        if any(
            name in item.nodeid
            for name in SHARED_ACCOUNT_JOURNEYS
        ):
            item.add_marker(
                pytest.mark.xdist_group("fpo_shared_account")
            )

    if SETTINGS.allow_destructive:
        return

    skip = pytest.mark.skip(
        reason=(
            "Changes shared backend data; "
            "set NEP_ALLOW_DESTRUCTIVE=true to run"
        )
    )

    for item in items:
        if "destructive" in item.keywords:
            item.add_marker(skip)


# --------------------------------------------------------------------------
# Base URL
# --------------------------------------------------------------------------

@pytest.fixture(scope="session")
def base_url() -> str:
    return SETTINGS.base_url


# --------------------------------------------------------------------------
# Browser launch configuration
# --------------------------------------------------------------------------

@pytest.fixture(scope="session")
def browser_type_launch_args(
    browser_type_launch_args: dict,
    pytestconfig: pytest.Config,
) -> dict:
    """Launch visible Chrome in a maximized window."""

    args = {**browser_type_launch_args}

    if SETTINGS.browser_channel and not args.get("channel"):
        args["channel"] = SETTINGS.browser_channel

    headed = SETTINGS.headed or pytestconfig.getoption(
        "headed", default=False
    )

    if headed:
        args["headless"] = False

        launch_args = list(args.get("args", []))

        required_args = [
            "--start-maximized",
            "--window-size=1920,1080",
        ]

        for argument in required_args:
            if argument not in launch_args:
                launch_args.append(argument)

        args["args"] = launch_args

    # Slow down browser actions for visual observation.
    args["slow_mo"] = 500

    return args


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict,
    pytestconfig: pytest.Config,
) -> dict:
    """Configure browser context and application settings."""

    headed = SETTINGS.headed or pytestconfig.getoption(
        "headed", default=False
    )

    return {
        **browser_context_args,
        "base_url": SETTINGS.base_url,
        "viewport": (
            None
            if headed
            else browser_context_args.get("viewport") or DESKTOP_VIEWPORT
        ),
        "locale": "en-IN",
        "timezone_id": "Asia/Kolkata",
        "permissions": ["microphone"],
    }


# --------------------------------------------------------------------------
# Context configuration
# --------------------------------------------------------------------------

def _configure(context: BrowserContext) -> BrowserContext:

    context.set_default_timeout(
        SETTINGS.default_timeout_ms
    )

    context.set_default_navigation_timeout(
        SETTINGS.navigation_timeout_ms
    )

    return context


@pytest.fixture
def context(
    new_context: Callable[..., BrowserContext],
) -> BrowserContext:
    """Create a guest browser context."""

    return _configure(new_context())


# --------------------------------------------------------------------------
# Authentication
# --------------------------------------------------------------------------

@pytest.fixture(scope="session")
def auth(
    browser: Browser,
    browser_context_args: dict,
) -> AuthManager:

    return AuthManager(browser, browser_context_args)


# --------------------------------------------------------------------------
# Keep browser open after execution
# --------------------------------------------------------------------------

@pytest.fixture(scope="session", autouse=True)
def hold_browser_open(request: pytest.FixtureRequest):

    if not request.config.getoption("keep_browser_open"):
        yield
        return

    browser: Browser = request.getfixturevalue("browser")

    context_args: dict = request.getfixturevalue(
        "browser_context_args"
    )

    auth: AuthManager = request.getfixturevalue("auth")

    persona = request.config.getoption(
        "keep_browser_persona"
    )

    yield

    context = _configure(
        browser.new_context(
            storage_state=auth.storage_state(persona),
            **context_args,
        )
    )

    page = context.new_page()

    page.goto(
        SETTINGS.url("/home"),
        wait_until="domcontentloaded",
    )

    print(
        f"{persona} browser is open. "
        "Close the Chrome window when finished."
    )

    try:
        page.wait_for_event("close", timeout=0)

    finally:
        context.close()


# --------------------------------------------------------------------------
# Persona login fixture
# --------------------------------------------------------------------------

@pytest.fixture
def login_as(
    new_context,
    auth: AuthManager,
) -> Callable[..., Page]:
    """Factory fixture: login_as('fpo') returns a signed-in page."""

    def _login_as(
        persona: str,
        viewport: dict | None = None,
        landing: str = "/home",
    ) -> Page:

        def open_page(state: str) -> Page:
            page = _configure(
                new_context(storage_state=state)
            ).new_page()

            if viewport:
                page.set_viewport_size(viewport)

            page.goto(
                SETTINGS.url(landing),
                wait_until="domcontentloaded",
            )
            return page

        def is_login_page(page: Page) -> bool:
            current_url = page.url.split("?", 1)[0].rstrip("/")
            login_url = SETTINGS.url("/login").rstrip("/")
            return current_url == login_url

        page = open_page(auth.storage_state(persona))
        if is_login_page(page):
            page.context.close()
            page = open_page(auth.refresh_storage_state(persona))
            if is_login_page(page):
                raise AssertionError(
                    f"Could not restore the {persona!r} session; "
                    "the application still redirected to the login page."
                )

        return page

    return _login_as


@pytest.fixture
def fpo_logged_in_page(login_as) -> Page:
    """Backwards-compatible fixture for FPO scenarios."""

    page = login_as("fpo")

    page.wait_for_url(
        "**/home",
        timeout=SETTINGS.navigation_timeout_ms,
    )

    return page


# --------------------------------------------------------------------------
# Scenario state
# --------------------------------------------------------------------------

@pytest.fixture
def scenario_state() -> dict:
    """Scratch space shared by the steps of one scenario."""

    return {}


@pytest.fixture(scope="session")
def test_data_dir() -> Path:
    return ROOT_DIR / "test_data"


# --------------------------------------------------------------------------
# Allure failure screenshots
# --------------------------------------------------------------------------

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call,
):

    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return

    funcargs = getattr(item, "funcargs", {})
    candidates = list(funcargs.values())

    state = funcargs.get("scenario_state")

    if isinstance(state, dict):
        candidates += list(state.values())

    pages = {
        id(value): value
        for value in candidates
        if isinstance(value, Page) and not value.is_closed()
    }

    for index, page in enumerate(pages.values()):

        try:
            path = capture_screenshot(
                page,
                f"{item.path.stem}-{item.name}-{index}",
            )

            report.user_properties.append(
                ("screenshot", str(path))
            )

            allure.attach.file(
                str(path),
                name=f"Failure screenshot ({page.url})",
                attachment_type=allure.attachment_type.PNG,
            )

        except Exception as exc:
            # Never mask the original test failure.
            print(
                f"Could not capture failure screenshot: {exc}"
            )
 