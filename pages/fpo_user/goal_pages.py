"""Goals & Roadmaps (/goals) and roadmap detail (/goals/:id?bottleneck_id=)."""

from __future__ import annotations

from playwright.sync_api import Locator, expect

from core.base_page import BasePage

EMPTY_GOALS = "No goals yet. Start a conversation to create your first goal."
NO_ROADMAP = "This goal does not have a roadmap yet."


class GoalsPage(BasePage):
    PATH = "/goals"

    @property
    def goal_titles(self) -> Locator:
        return self.page.get_by_role("heading", level=2)

    def goal_card(self, title: Locator) -> Locator:
        return title.locator("xpath=ancestor::*[.//button][1]")

    def expect_loaded(self) -> None:
        self.expect_visible(self.heading("Personalised Growth Roadmap"))
        expect(self.page.locator('[aria-busy="true"]')).to_have_count(0, timeout=30_000)

    def has_goals(self) -> bool:
        self.expect_loaded()
        expect(self.goal_titles.first.or_(self.page.get_by_text(EMPTY_GOALS))).to_be_visible()
        return self.goal_titles.count() > 0


class RoadmapPage(BasePage):
    @property
    def stage_toggles(self) -> Locator:
        return self.page.locator("section button[aria-expanded]")

    def expect_loaded(self) -> None:
        expect(self.page.locator('[aria-busy="true"]')).to_have_count(0, timeout=30_000)
        expect(self.stage_toggles.first.or_(self.page.get_by_text(NO_ROADMAP))).to_be_visible()
