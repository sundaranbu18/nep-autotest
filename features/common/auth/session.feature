@auth @session
Feature: Session, onboarding entry points and logout
  Source: nep-liftoff-web app/presentation/auth (AcceleratePhoneLogin,
  VerifyOTP, CompleteProfile, InstituteUserRegister), Logout, RoutePublic

  @regression @SES_001
  Scenario: Accelerate login validates the number before enabling Send OTP
    Given I am a signed-out visitor
    When I open the "/acceleratelogin" page
    Then I should see the heading "Get started"
    And the "Send OTP" button should be disabled
    When I enter "0123456789" in the accelerate phone field
    Then I should see the text "Please enter a valid mobile number"

  @regression @SES_002
  Scenario: The verify page needs a phone number first
    Given I am a signed-out visitor
    When I open the "/verify" page
    Then I should be sent to the login page

  @regression @SES_003
  Scenario: Complete profile needs a signed-in session
    Given I am a signed-out visitor
    When I open the "/create-profile" page
    Then I should be sent to the login page

  @regression @SES_004
  Scenario: A broken registration link explains itself
    Given I am a signed-out visitor
    When I open the "/register?user=bogus&cohort_id=1" page
    Then I should see the text "Something went wrong. Please check your registration link and try again."

  @regression @SES_005
  Scenario: A signed-in user is kept away from the login page
    Given I am logged in as the "fpo" persona
    When I open the "/login" page
    Then I should be on the "/home" page

  @regression @SES_006
  Scenario: The session survives a reload
    Given I am logged in as the "fpo" persona
    When I reload the page
    Then I should be signed in

  @smoke @SES_007
  Scenario: Logging out ends the session
    Given I am freshly logged in as the "fpo" persona
    When I log out
    Then I should be sent to the login page
    And the stored access token should be cleared
    When I open the "/home" page
    Then I should be sent to the login page

  @regression @SES_008
  Scenario: Back after logout does not reopen private pages
    Given I am freshly logged in as the "fpo" persona
    When I log out
    And I go back in the browser
    Then I should be sent to the login page
