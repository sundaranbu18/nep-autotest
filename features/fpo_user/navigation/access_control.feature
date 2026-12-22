@fpo_user @routing @access
Feature: Page access for FPO users
  Buyers / Service Providers / Community are gated by persona.
  Source: nep-liftoff-web app/router (RoutePrivate, LocalizedRouter),
  utils/surfaceAccess.ts

  Background:
    Given I am logged in as the "fpo" persona

  @regression @ACL_003
  Scenario: An unknown page sends a signed-in user home
    When I open the "/this-page-does-not-exist" page
    Then I should be on the "/home" page

  @regression @ACL_004
  Scenario: The 404 page offers a way home
    When I open the "/404" page
    And I click the "Go to Homepage" button
    Then I should be on the "/home" page

  @regression @ACL_006
  Scenario: Service Providers sends other personas home
    When I open the "/service-providers" page
    Then I should be on the "/home" page
