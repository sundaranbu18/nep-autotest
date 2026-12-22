class ShellLocators:
    """Signed-in shell (liftoff-web app/layout). No data-testids exist."""

    SHELL_BREAKPOINT_PX = 769
    PROFILE_ICON = "button.profile_container"
    # DesktopNav also renders an aria-hidden "measure" copy; always scope to nav.
    DESKTOP_NAV_ITEM = "nav.desktop-nav button.desktop-nav-item"
    DESKTOP_NAV_MORE = ".desktop-nav-more"
    MOBILE_MENU_BUTTON = "Open menu"  # opens the chat-history drawer (home/chat only)
    MOBILE_TAB_BAR = ".tab_container [role=tablist]"
    MOBILE_MORE_SHEET = ".tabs-programs-popup"
    PROFILE_MENU = ".logout-dropdown"
    MY_PROFILE = "My Profile"
    LOGOUT = "Logout"

    HOME = "Home"
    DASHBOARD = "Dashboard"
    EXPERT_CONNECT = "Expert Connect"
    KNOWLEDGE = "Knowledge library"
    BUYERS = "Buyers"
    SERVICE_PROVIDERS = "Service Providers"
    COMMUNITY = "Community Network"
