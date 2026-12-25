from playwright.sync_api import Page, expect
from pytest_bdd import parsers, scenarios, then, when

from pages.common.app_shell import AppShell

scenarios("fpo_user/navigation/navigation.feature")


@when("I click the header logo")
def click_logo(page: Page):
    page.locator("img.dashboard-header-logo").first.click()


@when("I open the avatar menu")
def open_avatar(page: Page):
    AppShell(page).open_profile_menu()


@then(parsers.parse('the avatar menu should offer "{item}"'))
def avatar_offers(page: Page, item: str):
    expect(AppShell(page).profile_menu_item(item).first).to_be_visible()


@when(parsers.parse('I open "{item}" in the navigation'))
def open_nav_menu(page: Page, item: str):
    shell = AppShell(page)
    shell.wait_for_nav_settled()
    item_button = shell.desktop_nav_item(item)
    if item_button.count() and item_button.first.is_visible():
        shell.click(item_button.first)
    else:
        shell.click(shell.more_menu.first)


@then(parsers.parse('the mobile tab bar should be shown with "{tab}" selectable'))
def mobile_tab_bar(page: Page, tab: str):
    shell = AppShell(page)
    expect(shell.mobile_tab_bar).to_be_visible()
    expect(shell.mobile_tab(tab)).to_be_visible()
    expect(page.locator("nav.desktop-nav")).to_be_hidden()
