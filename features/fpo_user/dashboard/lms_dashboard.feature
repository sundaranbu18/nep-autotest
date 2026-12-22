@fpo_user @lms_dashboard @fpo
Feature: LMS Dashboard shell
  "Dashboard" embeds the Moodle course dashboard for users with LMS courses.
  The dashboard content itself is covered by fpo_dashboard.feature.
  Source: nep-liftoff-web app/presentation/LmsDashboard, utils/LmsActivityLink.ts

  Background:
    Given I am logged in as the "fpo" persona

  @smoke @LMS_001
  Scenario: Dashboard embeds the LMS
    When I choose "Dashboard" in the navigation
    Then I should be on the "/lms-dashboard" page
    And the "LMS Dashboard" embedded page should load from the LMS host

  @regression @LMS_002
  Scenario: An activity link from a foreign host is ignored
    When I open the "/lms-dashboard?activity_id=https://example.com/x" page
    Then the "LMS Dashboard" embedded page should load from the LMS host
    And the "LMS Dashboard" embedded page should load from a URL not containing "example.com"

  @regression @LMS_003
  Scenario: Reloading the dashboard keeps the user on it
    When I open the "/lms-dashboard" page
    And I reload the page
    Then I should be on the "/lms-dashboard" page
