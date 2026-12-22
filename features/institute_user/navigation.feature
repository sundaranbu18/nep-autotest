@institute_user @shell @navigation
Feature: App shell navigation for institute users
  The navigation shows only the surfaces a persona may use.
  Source: nep-liftoff-web app/layout (Dashboard.tsx, DesktopNav, TabUtils.ts)

  @regression @NAV_002
  Scenario: Institute user's navigation
    Given I am logged in as the "institute" persona
    Then the navigation should offer "Service Providers"
    And the navigation should not offer "Buyers"
