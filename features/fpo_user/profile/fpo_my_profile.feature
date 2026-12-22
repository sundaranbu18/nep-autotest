@fpo_user
Feature: FPO My Profile and Dashboard

  Background:
    Given FPO user is logged in

  @smoke @FPO_001 @FPO_002 @FPO_003 @FPO_004 @FPO_005 @FPO_006 @TC_007 @TC_008
  Scenario: Verify profile and Dashboard in one login session
    When FPO user clicks the profile icon
    Then My Profile option should be visible
    When FPO user opens My Profile
    Then My Profile page should be displayed
    Then First Name field should be validated
    Then Last Name field should be validated
    Then Email ID field should be validated
    Then Country field should be validated
    Then City options should match the selected country
    Then Mobile Number field should be validated
    Then Revenue Range should switch to another option and restore its existing value
    When FPO Name is switched between Potato business to Food Business
    Then Primary Crops should switch from Millets to Maize and back
    Then Secondary Crops should select Maize, switch to Paddy, and back to Maize
    Then Language should be changed to Hindi and restored to English
    When FPO user saves the profile once
    Then profile should be saved successfully
    When FPO user returns to the Home page
    Then FPO user should be on the Home page
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    Then FPO Dashboard page should be displayed
    And Dashboard should display the welcome message
    And FPO user name should be displayed
    And all Dashboard flow validations should pass in this session
