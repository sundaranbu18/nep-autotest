"""The signed-in shell: desktop top nav (>=769px), profile avatar menu, and
the mobile bottom tab bar + "More" sheet (<769px). The mobile "Open menu"
hamburger opens the chat-history drawer, not navigation.

Desktop nav items are ``button.desktop-nav-item`` with the label in
``span.desktop-nav-label``; items that do not fit go under a "More" menu.
Which items appear depends on persona (see liftoff-web TabUtils.ts):
Home (all), Dashboard (LMS users; moves into the avatar menu once a cohort is
completed), Expert Connect (students), Knowledge library (non-guests),
Buyers (FPO), Service Providers (institute), Community Network (cohort completed).
"""

from __future__ import annotations

import re

from playwright.sync_api import Locator, expect

from core.base_page import BasePage
from locators.common.shell_locators import ShellLocators as L


class AppShell(BasePage):
    # ----- elements -------------------------------------------------------
    @property
    def profile_icon(self) -> Locator:
        return self.page.locator(L.PROFILE_ICON)

    @property
    def mobile_menu_button(self) -> Locator:
        return self.page.get_by_role("button", name=L.MOBILE_MENU_BUTTON)

    def is_mobile(self) -> bool:
        viewport = self.page.viewport_size or {"width": 1440}
        return viewport["width"] < L.SHELL_BREAKPOINT_PX

    def desktop_nav_item(self, label: str) -> Locator:
        return self.page.locator(L.DESKTOP_NAV_ITEM).filter(
            has_text=re.compile(rf"^\s*{re.escape(label)}\s*$")
        )

    @property
    def more_menu(self) -> Locator:
        return self.page.locator(L.DESKTOP_NAV_MORE)

    def menu_item(self, label: str) -> Locator:
        """Item in the "More" overflow menu (Base UI Menu)."""
        return self.page.get_by_role("menuitem", name=label)

    def profile_menu_item(self, label: str) -> Locator:
        """Avatar dropdown items are plain <div>s inside .logout-dropdown."""
        return self.page.locator(L.PROFILE_MENU).get_by_text(label, exact=True)

    @property
    def mobile_tab_bar(self) -> Locator:
        return self.page.locator(L.MOBILE_TAB_BAR)

    def mobile_tab(self, label: str) -> Locator:
        return self.mobile_tab_bar.get_by_role("tab", name=label)

    # ----- navigation -----------------------------------------------------
    def wait_for_nav_settled(self) -> None:
        """Persona-specific items (Buyers, Community...) render only once the
        profile has loaded, after the base nav. Wait for the network to go
        quiet before trusting what the nav shows."""
        try:
            self.page.wait_for_load_state("networkidle", timeout=self.settings.navigation_timeout_ms)
        except Exception:  # long-polling pages never go idle; fall through
            pass

    def go_to(self, label: str) -> None:
        """Open a top-level destination wherever the shell currently puts it."""
        self.wait_for_nav_settled()
        if self.is_mobile():
            tab = self.mobile_tab(label)
            if tab.count():
                self.click(tab.first)
            else:
                self.click(self.mobile_tab_bar.get_by_role("button", name="More"))
                self.click(self.page.locator(L.MOBILE_MORE_SHEET).get_by_text(label, exact=True).first)
            return

        item = self.desktop_nav_item(label)
        if item.count() and item.first.is_visible():
            self.click(item.first)
            return
        if self.more_menu.count() and self.more_menu.first.is_visible():
            self.click(self.more_menu.first)
            target = self.menu_item(label).first
            if target.count() and target.is_visible():
                self.click(target)
                return
            self.page.keyboard.press("Escape")
        # Some destinations (e.g. Dashboard after cohort completion) live in the avatar menu.
        self.open_profile_menu()
        self.click(self.profile_menu_item(label).first)

    def open_profile_menu(self) -> None:
        self.click(self.profile_icon)

    def logout(self) -> None:
        self.open_profile_menu()
        self.click(self.profile_menu_item(L.LOGOUT).first)

    def open_my_profile(self) -> None:
        self.open_profile_menu()
        self.click(self.profile_menu_item(L.MY_PROFILE).first)

    # ----- assertions -----------------------------------------------------
    def expect_signed_in(self) -> None:
        self.expect_visible(self.profile_icon)

    def nav_labels(self) -> list[str]:
        labels = self.page.locator(L.DESKTOP_NAV_ITEM).all_inner_texts()
        return [label.strip() for label in labels if label.strip()]

    def expect_nav_item(self, label: str, present: bool = True) -> None:
        """Checks the top nav, its "More" overflow and the avatar menu together."""
        self.expect_signed_in()
        self.wait_for_nav_settled()
        # Wait for the persona-dependent nav to settle (Home is always present).
        if self.is_mobile():
            expect(self.mobile_tab(L.HOME)).to_be_visible()
            found = self.mobile_tab(label).count() > 0
            if not found:
                self.click(self.mobile_tab_bar.get_by_role("button", name="More"))
                found = self.page.locator(L.MOBILE_MORE_SHEET).get_by_text(label, exact=True).count() > 0
                self.page.keyboard.press("Escape")
            assert found == present, f"Mobile nav item {label!r} expected present={present}"
            return
        expect(self.desktop_nav_item(L.HOME).first).to_be_visible()

        found = self.desktop_nav_item(label).count() > 0
        if not found and self.more_menu.count():
            self.more_menu.first.click()
            found = self.menu_item(label).count() > 0
            self.page.keyboard.press("Escape")
        if not found:
            self.open_profile_menu()
            found = self.profile_menu_item(label).count() > 0
            self.page.keyboard.press("Escape")

        assert found == present, (
            f"Navigation item {label!r} expected {'present' if present else 'absent'}; "
            f"top nav shows {self.nav_labels()!r}"
        )

    def expect_nav_active(self, label: str) -> None:
        expect(self.desktop_nav_item(label).first).to_have_class(re.compile(r"\bactive\b"))
