@shell @navigation
Feature: App shell navigation by persona
  The top nav (desktop) and bottom tab bar (mobile) show only the surfaces a
  persona may use; the avatar menu holds My Profile and Logout.
  Source: nep-liftoff-web app/layout (Dashboard.tsx, DesktopNav, TabUtils.ts)

  @smoke @NAV_001
  Scenario: FPO user's navigation
    Given I am logged in as the "fpo" persona
    Then the navigation should offer "Home"
    And the navigation should offer "Expert Connect"
    And the navigation should offer "Buyers"
    And the navigation should offer "Knowledge library"
    And the navigation should not offer "Service Providers"

  @regression @NAV_002
  Scenario: Institute user's navigation
    Given I am logged in as the "institute" persona
    Then the navigation should offer "Service Providers"
    And the navigation should not offer "Buyers"

  @regression @NAV_003
  Scenario: Self-serve entrepreneur's navigation
    Given I am logged in as the "entrepreneur" persona
    Then the navigation should offer "Expert Connect"
    And the navigation should not offer "Buyers"
    And the navigation should not offer "Service Providers"
    And the navigation should not offer "Community Network"

  @regression @NAV_004
  Scenario: Cohort-completed user's navigation includes Community Network
    Given I am logged in as the "cohort_completed" persona
    Then the navigation should offer "Community Network"

  @regression @NAV_005
  Scenario Outline: Navigation items open their pages and are highlighted
    Given I am logged in as the "fpo" persona
    When I choose "<item>" in the navigation
    Then I should be on the "<path>" page
    And the "<item>" navigation item should be active

    Examples:
      | item              | path            |
      | Expert Connect    | /browse-mentors |
      | Knowledge library | /knowledge      |
      | Buyers            | /buyers         |
      | Home              | /home           |

  @regression @NAV_006
  Scenario: The logo returns to Home
    Given I am logged in as the "fpo" persona
    When I open the "/browse-mentors" page
    And I click the header logo
    Then I should be on the "/home" page

  @regression @NAV_007
  Scenario: The avatar menu offers My Profile and Logout
    Given I am logged in as the "fpo" persona
    When I open the avatar menu
    Then the avatar menu should offer "My Profile"
    And the avatar menu should offer "Logout"

  @regression @NAV_008
  Scenario: Our Programs lists the Wadhwani programmes
    Given I am logged in as the "fpo" persona
    When I open "Our Programs" in the navigation
    Then I should see the text "Wadhwani Liftoff"
    And I should see the text "Wadhwani Accelerate"
    And I should see the text "Wadhwani Ignite"

  @regression @mobile @NAV_009
  Scenario: Mobile shows a bottom tab bar instead of the top nav
    Given I am logged in as the "fpo" persona on a mobile screen
    When I open the "/browse-mentors" page
    Then the mobile tab bar should be shown with "Home" selectable
    And the navigation should offer "Expert Connect"
