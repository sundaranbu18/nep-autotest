@auth @login
Feature: Phone + WhatsApp OTP login
  Guests sign in on /login: mobile number + terms -> Send OTP -> 4-digit
  code in the "Verify your mobile number" dialog.
  Source: nep-liftoff-web app/presentation/auth/PhoneLogin

  Background:
    Given I am a signed-out visitor
    And I open the "/login" page

  @smoke @AUTH_001
  Scenario: The login page renders for a guest
    Then the mobile number field should be shown
    And I should see the text "Welcome to Wadhwani Entrepreneur AI"
    And I should see the text "I agree to the Terms of use and Privacy policy"
    And the country code should default to "+91"

  @regression @AUTH_002
  Scenario: Send OTP stays disabled until the terms are accepted
    When I enter "9876543210" as the mobile number
    Then the "Send OTP" button should be disabled
    When I accept the terms
    Then the "Send OTP" button should be enabled
    When I accept the terms
    Then the "Send OTP" button should be disabled

  @regression @AUTH_003
  Scenario: The mobile number field keeps digits only, up to 10 for India
    When I type "98ab76-54 3210999" as the mobile number
    Then the mobile number field should contain "9876543210"

  @regression @AUTH_004
  Scenario Outline: Invalid mobile numbers are rejected
    When I enter "<number>" as the mobile number
    And I accept the terms
    And I click the "Send OTP" button
    Then the mobile number error should read "<message>"

    Examples:
      | number     | message                                    |
      | 98765      | Please enter a valid 10-digit phone number |
      | 0123456789 | Please enter a valid 10-digit phone number |

  @regression @AUTH_014
  Scenario: An empty mobile number is required
    When I accept the terms
    And I click the "Send OTP" button
    Then the mobile number error should read "Phone number is required"

  @regression @AUTH_005
  Scenario: The country code can be searched and changed
    When I open the country code list
    Then the country codes "United States of America +1, Mexico +52, Brazil +55, Indonesia +62, India +91" should be offered
    When I search the country code list for "Brazil"
    And I pick the country code "Brazil +55"
    Then the country code should default to "+55"

  @regression @AUTH_006
  Scenario: Terms and privacy links open the Wadhwani Foundation policies
    Then the "Terms of use" link should point to "https://wadhwanifoundation.org/terms/"
    And the "Privacy policy" link should point to "https://wadhwanifoundation.org/privacy-policy/"

  @regression @AUTH_007
  Scenario: The header offers Our Programs and About us
    When I click the "Our Programs" button
    Then I should see the text "Wadhwani Liftoff"
    And I should see the text "Wadhwani Accelerate"
    And I should see the text "Wadhwani Ignite"

  @smoke @AUTH_008
  Scenario: Requesting an OTP opens the verification dialog
    When I request an OTP for the "fpo" persona
    Then I should see the dialog "Verify your mobile number"
    And the OTP dialog should mention the "fpo" persona's number
    And I should see the text "Resend OTP in"
    And the "Verify mobile number" button should be disabled
    When I enter "12" as the OTP
    Then the "Verify mobile number" button should be disabled

  @regression @AUTH_009
  Scenario: A wrong OTP is rejected
    When I request an OTP for the "fpo" persona
    And I enter the invalid OTP
    And I click the "Verify mobile number" button
    Then the OTP error should read "Invalid OTP. Please try again"
    And I should be on the "/login" page

  @regression @AUTH_010
  Scenario: Closing the OTP dialog keeps the number
    When I request an OTP for the "fpo" persona
    And I close the OTP dialog
    Then the dialog "Verify your mobile number" should be closed
    And the mobile number field should contain the "fpo" persona's number

  @regression @AUTH_011
  Scenario: Resend becomes available after the countdown
    When I request an OTP for the "fpo" persona
    And I wait for the OTP resend countdown to finish
    Then I should see the "Resend OTP" button

  @smoke @AUTH_012
  Scenario: A correct OTP signs the user in
    When I request an OTP for the "fpo" persona
    And I enter the "fpo" persona's OTP
    And I click the "Verify mobile number" button
    Then I should be signed in

  @regression @AUTH_013
  Scenario: Retrying after a wrong OTP signs the user in
    When I request an OTP for the "fpo" persona
    And I enter the invalid OTP
    And I click the "Verify mobile number" button
    Then the OTP error should read "Invalid OTP. Please try again"
    When I enter the "fpo" persona's OTP
    And I click the "Verify mobile number" button
    Then I should be signed in
