@fpo_user
Feature: FPO Dashboard

  Background:
    Given FPO user is the Home page

  @TC_001
  Scenario: Verify FPO Dashboard page is displayed
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    Then FPO Dashboard page should be displayed

  @TC_002
  Scenario: Verify Dashboard welcome message and user name
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    Then Dashboard should display the welcome message
    And logged-in FPO user name should be displayed

  @TC_003
  Scenario: Verify FPO cohort name is displayed
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    Then FPO cohort name should be displayed

  @TC_004
  Scenario: Verify Expert 1-1 Meetings Booked count
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    Then Expert 1-1 Meetings Booked count should be displayed

  @TC_005
  Scenario: Verify Workshops Attended count
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    Then Workshops Attended count should be displayed

  @TC_006
  Scenario: Verify all topics and sessions are displayed in the left panel
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    Then all topics and sessions should be displayed in the left panel

  @TC_007
  Scenario: Verify user can switch between topics and sessions
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    When FPO user selects a topic from the left panel
    Then the corresponding topic content should be displayed

  @TC_008
  Scenario: Verify completed FPO Zoom meeting activity
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    And FPO user opens the FPO Events section
    Then completed Zoom meeting activity should be displayed

  @TC_009
  Scenario: Verify latest FPO Zoom meeting details and registration
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    And FPO user opens the FPO Events section
    Then latest Zoom meeting details should be displayed
    And FPO user should be able to register for the meeting

  @TC_010
  Scenario: Verify upcoming Zoom meeting is not yet joinable
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    And FPO user opens the FPO Events section
    Then upcoming Zoom meeting should not be joinable yet
    And Zoom meeting should not have a leave action before joining

  @TC_011
  Scenario: Verify submitted Business Activities display completion status
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    And FPO user opens the Business Activity section
    Then submitted activities should display a green completion indicator

  @TC_012
  Scenario: Verify My Cohort page navigation
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    And FPO user clicks the My Cohort option
    Then FPO My Cohort page should be displayed

  @TC_013
  Scenario: Verify cohort name and details
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    And FPO user clicks the My Cohort option
    Then cohort name and details should be displayed

  @TC_014
  Scenario: Verify Program Manager details
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    And FPO user clicks the My Cohort option
    Then Program Manager details should be displayed

  @TC_015
  Scenario: Verify members in your cohort details
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    And FPO user clicks the My Cohort option
    Then cohort member names should be displayed
    And cohort member locations should be displayed
    And cohort member company names should be displayed
    And cohort member email addresses should be displayed

  @TC_016
  Scenario: Verify user can navigate back to Dashboard
    When FPO user clicks the profile icon
    And FPO user clicks the Dashboard option
    And FPO user clicks the My Cohort option
    And FPO user navigates back to Dashboard
    Then FPO Dashboard page should be displayed