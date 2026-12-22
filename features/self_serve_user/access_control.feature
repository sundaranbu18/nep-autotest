@self_serve_user @routing @access
Feature: Page access for self-serve users
  Buyers / Service Providers / Community are gated by persona.
  Source: nep-liftoff-web app/router (RoutePrivate, LocalizedRouter),
  utils/surfaceAccess.ts

  Background:
    Given I am logged in as the "entrepreneur" persona

  @regression @ACL_005
  Scenario: Buyers is refused to non-FPO users with an explanation
    When I open the "/buyers" page
    Then I should see the dialog "Buyer profile unavailable"
    And I should see the text "This Buyer profile is currently accessible only to FPO program beneficiaries."
    When I click the "Go to Home" button
    Then I should be on the "/home" page

  @regression @ACL_006
  Scenario: Service Providers sends other personas home
    When I open the "/service-providers" page
    Then I should be on the "/home" page

  @regression @ACL_007
  Scenario: Community sends users without a completed cohort home
    When I open the "/community" page
    Then I should be on the "/home" page
