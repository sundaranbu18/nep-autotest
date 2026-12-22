from dataclasses import replace
from types import SimpleNamespace

from playwright.sync_api import expect

from config.settings import SETTINGS
from core import dashboard
from core.dashboard import pytest_bdd_before_scenario, pytest_bdd_before_step


def test_bdd_step_banner_and_interaction_highlight(page, request, monkeypatch):
    monkeypatch.setattr(dashboard, "SETTINGS", replace(SETTINGS, highlight=True))
    page.set_content('<button type="button">Continue</button>')

    feature = SimpleNamespace(name="Authentication")
    scenario = SimpleNamespace(name="Valid OTP signs the user in")
    step = SimpleNamespace(keyword="When ", name='I click the "Verify" button')

    pytest_bdd_before_scenario(request, feature, scenario)
    pytest_bdd_before_step(
        request,
        feature,
        scenario,
        step,
        step_func=None,
    )

    expect(page.locator("#nep-running-step")).to_contain_text(
        "Authentication / Valid OTP signs the user in"
    )
    expect(page.locator("#nep-running-step")).to_contain_text(
        'When I click the "Verify" button'
    )

    button = page.get_by_role("button", name="Continue")
    button.click()
    expect(button).to_have_css("outline-width", "3px")
