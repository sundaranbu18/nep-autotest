from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import Locator, Page

from config.settings import ROOT_DIR, SETTINGS

SCREENSHOT_DIR = ROOT_DIR / "reports" / "screenshots"

_RUNNING_STEP_SCRIPT = """
data => {
    const bannerId = "nep-running-step";
    let banner = document.getElementById(bannerId);

    if (!banner) {
        banner = document.createElement("div");
        banner.id = bannerId;
        banner.setAttribute("role", "status");
        banner.setAttribute("aria-live", "polite");
        Object.assign(banner.style, {
            position: "fixed",
            top: "8px",
            left: "50%",
            transform: "translateX(-50%)",
            zIndex: "2147483647",
            maxWidth: "calc(100vw - 24px)",
            padding: "8px 12px",
            borderLeft: "5px solid #f47920",
            borderRadius: "8px",
            background: "#0f172a",
            color: "#fff",
            boxShadow: "0 2px 10px rgba(0, 0, 0, .3)",
            font: "12px/1.4 Segoe UI, sans-serif",
            pointerEvents: "none",
            overflowWrap: "anywhere"
        });

        const flow = document.createElement("div");
        flow.dataset.role = "flow";
        flow.style.fontWeight = "700";

        const step = document.createElement("div");
        step.dataset.role = "step";

        banner.append(flow, step);
        (document.body || document.documentElement).appendChild(banner);
    }

    banner.querySelector('[data-role="flow"]').textContent =
        `${data.feature} / ${data.scenario}`;
    banner.querySelector('[data-role="step"]').textContent = data.step;

    const state = window.__nepRunningStepHighlight ||
        (window.__nepRunningStepHighlight = { active: null, original: null });

    function restoreActiveElement() {
        if (!state.active || !state.original) return;
        for (const [property, value] of Object.entries(state.original)) {
            if (value.value) {
                state.active.style.setProperty(property, value.value, value.priority);
            } else {
                state.active.style.removeProperty(property);
            }
        }
        state.active = null;
        state.original = null;
    }

    function highlightTarget(event) {
        const origin = event.target;
        if (!(origin instanceof Element) || origin.closest(`#${bannerId}`)) return;

        const target = origin.closest(
            'button, a, input, textarea, select, label, [role="button"], [role="link"], [tabindex]'
        ) || origin;
        if (target === document.body || target === document.documentElement) return;
        if (state.active === target) return;

        restoreActiveElement();
        state.active = target;
        state.original = {};
        for (const property of ["outline", "outline-offset", "background-color"]) {
            state.original[property] = {
                value: target.style.getPropertyValue(property),
                priority: target.style.getPropertyPriority(property)
            };
        }
        target.style.setProperty("outline", "3px solid #e11d48", "important");
        target.style.setProperty("outline-offset", "2px", "important");
        target.style.setProperty("background-color", "#fff3a3", "important");
    }

    if (!window.__nepRunningStepListenersInstalled) {
        document.addEventListener("click", highlightTarget, true);
        document.addEventListener("focusin", highlightTarget, true);
        document.addEventListener("input", highlightTarget, true);
        document.addEventListener("change", highlightTarget, true);
        window.__nepRunningStepListenersInstalled = true;
    }
}
"""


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


def show_running_step(page: Page, feature: str, scenario: str, step: str) -> None:
    """Show the active BDD flow and highlight interacted elements in the page."""
    page.evaluate(
        _RUNNING_STEP_SCRIPT,
        {"feature": feature, "scenario": scenario, "step": step},
    )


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
