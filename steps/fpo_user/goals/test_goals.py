import re

import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import scenarios, then, when

from pages.fpo_user.goal_pages import EMPTY_GOALS, NO_ROADMAP, GoalsPage, RoadmapPage

scenarios("fpo_user/goals/goals_roadmaps.feature")


@then("the goals page should list goals or say there are none yet")
def goals_or_empty(page: Page):
    goals = GoalsPage(page)
    goals.expect_loaded()
    expect(goals.goal_titles.first.or_(page.get_by_text(EMPTY_GOALS))).to_be_visible()


@then('every goal card should show "Goal", a title and at least one roadmap')
def goal_cards(page: Page):
    goals = GoalsPage(page)
    if not goals.has_goals():
        pytest.skip("This persona has no goals yet")
    for title in goals.goal_titles.all():
        card = goals.goal_card(title)
        expect(title).not_to_have_text("")
        expect(card.get_by_text("Goal", exact=True)).to_be_visible()
        expect(card.get_by_text("Roadmap", exact=True)).to_be_visible()
        expect(card.get_by_role("button").first).to_be_visible()


@when("I open the first roadmap of the first goal")
def open_first_roadmap(page: Page):
    goals = GoalsPage(page)
    if not goals.has_goals():
        pytest.skip("This persona has no goals yet")
    card = goals.goal_card(goals.goal_titles.first)
    goals.click(card.get_by_role("button").first)
    RoadmapPage(page).expect_loaded()


@then("the roadmap should show numbered stages or say it has no roadmap yet")
def roadmap_stages(page: Page):
    roadmap = RoadmapPage(page)
    roadmap.expect_loaded()
    if roadmap.stage_toggles.count():
        expect(roadmap.stage_toggles.first).to_contain_text(re.compile(r"Stage 1"))
    else:
        expect(page.get_by_text(NO_ROADMAP)).to_be_visible()


@when("I toggle the first roadmap stage")
def toggle_stage(page: Page, scenario_state: dict):
    roadmap = RoadmapPage(page)
    roadmap.expect_loaded()
    if not roadmap.stage_toggles.count():
        pytest.skip("Roadmap has no stages")
    toggle = roadmap.stage_toggles.first
    scenario_state["expanded"] = toggle.get_attribute("aria-expanded")
    roadmap.click(toggle)


@then("the first roadmap stage should change its expanded state")
def stage_toggled(page: Page, scenario_state: dict):
    flipped = "false" if scenario_state["expanded"] == "true" else "true"
    expect(RoadmapPage(page).stage_toggles.first).to_have_attribute("aria-expanded", flipped)
