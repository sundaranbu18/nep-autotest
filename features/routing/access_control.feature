@routing @access
Feature: Route guards, persona gates and deep links
  Private routes need a session; Buyers / Service Providers / Community are
  gated by persona; some deep links are remembered across login.
  Source: nep-liftoff-web app/router (RoutePrivate, RoutePublic,
  LocalizedRouter), utils/surfaceAccess.ts, utils/*Link.ts

  @smoke @ACL_001
  Scenario Outline: Guests are sent to login from private pages
    Given I am a signed-out visitor
    When I open the "<path>" page
    Then I should be sent to the login page

    Examples:
      | path                 |
      | /home                |
      | /chat                |
      | /browse-mentors      |
      | /buyers              |
      | /service-providers   |
      | /community           |
      | /lms-dashboard       |
      | /knowledge           |
      | /goals               |
      | /language-selection  |
      | /onboarding          |

  @regression @ACL_002
  Scenario Outline: Root and language-less URLs resolve to the localized app
    Given I am a signed-out visitor
    When I open the raw URL path "<path>"
    Then I should be sent to the login page

    Examples:
      | path   |
      | /      |
      | /en    |
      | /login |

  @regression @ACL_003
  Scenario: An unknown page sends a signed-in user home
    Given I am logged in as the "fpo" persona
    When I open the "/this-page-does-not-exist" page
    Then I should be on the "/home" page

  @regression @ACL_004
  Scenario: The 404 page offers a way home
    Given I am logged in as the "fpo" persona
    When I open the "/404" page
    And I click the "Go to Homepage" button
    Then I should be on the "/home" page

  @regression @ACL_005
  Scenario Outline: Buyers is refused to non-FPO users with an explanation
    Given I am logged in as the "<persona>" persona
    When I open the "/buyers" page
    Then I should see the dialog "Buyer profile unavailable"
    And I should see the text "This Buyer profile is currently accessible only to FPO program beneficiaries."
    When I click the "Go to Home" button
    Then I should be on the "/home" page

    Examples:
      | persona      |
      | institute    |
      | entrepreneur |

  @regression @ACL_006
  Scenario Outline: Service Providers sends other personas home
    Given I am logged in as the "<persona>" persona
    When I open the "/service-providers" page
    Then I should be on the "/home" page

    Examples:
      | persona      |
      | fpo          |
      | entrepreneur |

  @regression @ACL_007
  Scenario: Community sends users without a completed cohort home
    Given I am logged in as the "entrepreneur" persona
    When I open the "/community" page
    Then I should be on the "/home" page

  @regression @ACL_008
  Scenario: A signed-out expert link is remembered for after login
    Given I am a signed-out visitor
    When I open the "/mentor/0123456789abcdef01234567" page
    Then I should be sent to the login page
    And the pending "@pendingMentor" link should be "0123456789abcdef01234567"

  @regression @ACL_009
  Scenario: A malformed expert link is not remembered
    Given I am a signed-out visitor
    When I open the "/mentor/abc" page
    Then I should be sent to the login page
    And there should be no pending "@pendingMentor" link

  @regression @ACL_010
  Scenario: A signed-out buyer link is remembered for after login
    Given I am a signed-out visitor
    When I open the "/buyers/0123456789abcdef01234567/Turmeric" page
    Then I should be sent to the login page
    And the pending "@pendingBuyer" link should mention "Turmeric"

  @regression @ACL_011
  Scenario: A guest's language prefix follows their country
    Given I am a signed-out visitor
    When I open the raw URL path "/hi/login"
    Then I should be sent to the login page

  @regression @ACL_012
  Scenario: The announcement ticker shows and can be dismissed for the session
    Given I am a signed-out visitor
    And an announcement "Scheduled maintenance tonight" is live
    When I open the "/login" page
    Then the announcement ticker should show "Scheduled maintenance tonight"
    When I dismiss the announcement ticker
    Then the announcement ticker should be hidden
    When I reload the page
    Then the announcement ticker should be hidden

  @regression @ACL_013
  Scenario: A disabled announcement is not shown
    Given I am a signed-out visitor
    And an announcement "Old notice" is disabled
    When I open the "/login" page
    Then the announcement ticker should be hidden
