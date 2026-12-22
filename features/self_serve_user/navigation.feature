@self_serve_user @shell @navigation
Feature: App shell navigation for self-serve users
  The navigation shows only the surfaces a persona may use.
  Source: nep-liftoff-web app/layout (Dashboard.tsx, DesktopNav, TabUtils.ts)

  @regression @NAV_003
  Scenario: Self-serve entrepreneur's navigation
    Given I am logged in as the "entrepreneur" persona
    Then the navigation should offer "Expert Connect"
    And the navigation should not offer "Buyers"
    And the navigation should not offer "Service Providers"
    And the navigation should not offer "Community Network"
