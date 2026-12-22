"""Root fixtures and hooks for the NEP Liftoff E2E suite.

Browser/context lifecycle is owned by pytest-playwright (so ``--browser``,
``--headed``, ``--tracing``, ``--video`` and ``--screenshot`` all work). This
file only layers on project configuration, persona logins and reporting.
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
from utils.helpers import capture_screenshot

FEATURES_DIR = ROOT_DIR / "features"
pytest_plugins = ["core.dashboard"]  # writes reports/dashboard.html
from core.viewports import DESKTOP_VIEWPORT


# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------
# Auto-retrying assertions wait as long as actions do (Playwright default: 5s).
expect.set_options(timeout=SETTINGS.default_timeout_ms)

def pytest_configure(config: pytest.Config) -> None:
    """Register every Gherkin tag as a marker so --strict-markers stays useful."""
    tag_pattern = re.compile(r"(?<!\S)@([\w-]+)")
    tags: set[str] = set()
    for feature in FEATURES_DIR.rglob("*.feature"):
        for line in feature.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("@"):
                tags.update(tag_pattern.findall(line))
    for tag in sorted(tags):
        config.addinivalue_line("markers", f"{tag}: Gherkin tag")


def pytest_report_header(config: pytest.Config) -> list[str]:
    configured = [k for k, p in SETTINGS.personas.items() if p.configured]
    return [
        f"NEP env: {SETTINGS.env}  base_url: {SETTINGS.base_url}  lang: {SETTINGS.language}",
        f"Personas configured: {', '.join(configured) or 'none'}",
        f"Destructive scenarios: {'enabled' if SETTINGS.allow_destructive else 'skipped'}",
    ]


SHARED_ACCOUNT_JOURNEYS = (
    "fpo_user/dashboard/test_fpo_dashboard.py",
    "fpo_user/buyers/test_fpo_buyers.py",
    "fpo_user/buyers/test_buyers.py",
    "fpo_user/profile/test_fpo_my_profile.py",
    "fpo_user/community/test_fpo_community_network.py",
    # Connect/withdraw scenarios here pick the same founders (e.g. the
    # designated test profile) as the community journey above.
    "fpo_user/community/test_community.py",
    "fpo_user/profile/test_my_profile.py",
)


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    known_issue = pytest.mark.xfail(
        reason="Known app defect, see the comment above the scenario", strict=False
    )
    for item in items:
        if "known_issue" in item.keywords:
            item.add_marker(known_issue)
        # Long journeys that read and change the same FPO account's profile,
        # meetings and requests clash when run side by side. With
        # --dist loadgroup they all run, in turn, on one xdist worker.
        if any(name in item.nodeid for name in SHARED_ACCOUNT_JOURNEYS):
            item.add_marker(pytest.mark.xdist_group("fpo_shared_account"))
    if SETTINGS.allow_destructive:
        return
    skip = pytest.mark.skip(
        reason="Changes shared backend data; set NEP_ALLOW_DESTRUCTIVE=true to run"
    )
    for item in items:
        if "destructive" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(scope="session")
def base_url() -> str:
    return SETTINGS.base_url


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict) -> dict:
    args = {**browser_type_launch_args}
    if SETTINGS.browser_channel and not args.get("channel"):
        args["channel"] = SETTINGS.browser_channel
    if SETTINGS.headed:
        args["headless"] = False
    if SETTINGS.slow_mo_ms:
        args["slow_mo"] = SETTINGS.slow_mo_ms
    return args


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict) -> dict:
    return {
        **browser_context_args,
        "base_url": SETTINGS.base_url,
        "viewport": browser_context_args.get("viewport") or DESKTOP_VIEWPORT,
        "locale": "en-IN",
        "timezone_id": "Asia/Kolkata",
        # The chat composer offers voice input; never block on a permission prompt.
        "permissions": ["microphone"],
    }


def _configure(context: BrowserContext) -> BrowserContext:
    context.set_default_timeout(SETTINGS.default_timeout_ms)
    context.set_default_navigation_timeout(SETTINGS.navigation_timeout_ms)
    return context


@pytest.fixture
def context(new_context: Callable[..., BrowserContext]) -> BrowserContext:
    """Guest (signed-out) context with project timeouts."""
    return _configure(new_context())


# --------------------------------------------------------------------------
# Personas
# --------------------------------------------------------------------------
@pytest.fixture(scope="session")
def auth(browser: Browser, browser_context_args: dict) -> AuthManager:
    return AuthManager(browser, browser_context_args)


@pytest.fixture
def login_as(new_context, auth: AuthManager) -> Callable[..., Page]:
    """Factory: ``login_as("fpo")`` -> a signed-in Page on /home.

    ``viewport`` lets a scenario run the same persona at mobile width.
    """

    def _login_as(persona: str, viewport: dict | None = None, landing: str = "/home") -> Page:
        state = auth.storage_state(persona)
        page = _configure(new_context(storage_state=state)).new_page()
        if viewport:
            # browser_context_args already sets a viewport, so resize the page
            # rather than passing a second one to new_context.
            page.set_viewport_size(viewport)
        page.goto(SETTINGS.url(landing), wait_until="domcontentloaded")
        return page

    return _login_as


@pytest.fixture
def fpo_logged_in_page(login_as) -> Page:
    """Backwards-compatible fixture used by the original FPO scenarios."""
    page = login_as("fpo")
    page.wait_for_url("**/home", timeout=SETTINGS.navigation_timeout_ms)
    return page


@pytest.fixture
def scenario_state() -> dict:
    """Scratch space shared by the steps of one scenario."""
    return {}


@pytest.fixture(scope="session")
def test_data_dir() -> Path:
    return ROOT_DIR / "test_data"


# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call):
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
            path = capture_screenshot(page, f"{item.path.stem}-{item.name}-{index}")
            report.user_properties.append(("screenshot", str(path)))
            allure.attach.file(
                str(path),
                name=f"Failure screenshot ({page.url})",
                attachment_type=allure.attachment_type.PNG,
            )
        except Exception as exc:  # never mask the real failure
            print(f"Could not capture failure screenshot: {exc}")
