@fpo_user @goals
Feature: Personalised Growth Roadmap
  Goals created from GenieAI conversations are listed with their roadmap
  bottlenecks; each roadmap is a series of stages with step statuses.
  Source: nep-liftoff-web app/presentation/GoalRoadmap, ChatHistorySidebar

  Background:
    Given I am logged in as the "fpo" persona

  @smoke @GOAL_001
  Scenario: Goals and Roadmap opens from the conversation sidebar
    When I open the "Personalised Growth Roadmap" entry in the conversation sidebar
    Then I should be on the "/goals" page
    And I should see the heading "Personalised Growth Roadmap"
    And the goals page should list goals or say there are none yet

  @regression @GOAL_002
  Scenario: Each goal card shows its roadmap bottlenecks
    When I open the "/goals" page
    Then every goal card should show "Goal", a title and at least one roadmap

  @regression @GOAL_003
  Scenario: Opening a roadmap shows its stages
    When I open the "/goals" page
    And I open the first roadmap of the first goal
    Then the URL should contain "bottleneck_id="
    And the roadmap should show numbered stages or say it has no roadmap yet

  @regression @GOAL_004
  Scenario: Stage blocks expand and collapse
    When I open the "/goals" page
    And I open the first roadmap of the first goal
    And I toggle the first roadmap stage
    Then the first roadmap stage should change its expanded state

  # Known app defect (dev, 2026-12-10): on desktop the fixed header logo
  # covers the roadmap Back button, so it cannot be clicked.
  @regression @known_issue @GOAL_005
  Scenario: Back from a roadmap returns to the goals list
    When I open the "/goals" page
    And I open the first roadmap of the first goal
    And I click the "Back" button
    Then I should be on the "/goals" page

  @regression @GOAL_006
  Scenario: A goal link without a bottleneck shows no roadmap
    When I open the "/goals/000000000000000000000000" page
    Then I should see the text "This goal does not have a roadmap yet."
