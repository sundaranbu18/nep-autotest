@fpo_user @experts
Feature: Expert Connect — browse experts and request a meeting
  Students browse experts from their programmes, filter them, and request a
  meeting slot from an expert card or the expert profile page.
  Source: nep-liftoff-web app/presentation/BrowseMentors, MentorDetails,
  VentureSupportContainer/CalendarComponent(V2)

  Background:
    Given I am logged in as the "fpo" persona

  @smoke @EXP_001
  Scenario: Expert Connect lists experts
    When I choose "Expert Connect" in the navigation
    Then I should be on the "/browse-mentors" page
    And I should see the heading "Experts"
    And at least one expert card should be listed

  @regression @EXP_002
  Scenario: FPO users filter experts by Crop instead of Industry
    When I open the "/browse-mentors" page
    Then the expert filters "Crop, Skills, Language" should be offered
    And the expert filter "Industry" should not be offered

  @regression @EXP_003
  Scenario: A short search does not filter
    When I open the "/browse-mentors" page
    And I search experts for "ab"
    Then I should not see the "Clear all filters" button

  @regression @EXP_004
  Scenario: Searching by expert name filters the list and offers suggestions
    When I open the "/browse-mentors" page
    And I search experts for the first expert's first name
    Then an expert name suggestion should be offered
    And every expert card should match the expert search
    And I should see the "Clear all filters" button
    When I click the "Clear search" button
    Then the expert search box should be empty

  @regression @EXP_005
  Scenario: Searching for an unknown expert shows the empty state
    When I open the "/browse-mentors" page
    And I search experts for "zzqx-no-such-expert"
    Then I should see the text "No experts found"
    And I should see the text "Try adjusting your search or filters"

  @regression @EXP_006
  Scenario: Picking a facet value shows a count badge and can be reset
    When I open the "/browse-mentors" page
    And I pick the first option of the "Language" expert filter
    Then the "Language" expert filter should show a count of 1
    And I should see the "Clear all filters" button
    When I click the "Clear all filters" button
    Then I should not see the "Clear all filters" button

  @regression @EXP_007
  Scenario: Load more reveals more expert cards
    When I open the "/browse-mentors" page
    Then loading more experts should add cards when more exist

  @regression @EXP_008
  Scenario: An expert card shows its profile summary
    When I open the "/browse-mentors" page
    Then the first expert card should show the "Profile Summary" and "Request meeting" tabs
    And the first expert card should show "Speaks:" and "Bio"

  @regression @EXP_009
  Scenario: Request a meeting opens the slot picker
    When I open the "/browse-mentors" page
    And I start a meeting request with the first available expert
    Then I should see the text "Select a slot"
    And I should see the text "Expert name"
    And the "Confirm slot and proceed" button should be disabled
    When I go back to the expert profile from the slot picker
    Then I should see the text "Request a meeting"

  @regression @EXP_010
  Scenario: The FPO meeting form validates every required field
    When I open the "/browse-mentors" page
    And I start a meeting request with the first available expert
    And I pick the first open meeting slot
    And I click the "Confirm slot and proceed" button
    Then I should see the text "Fill details"
    When I click the "Send request to expert" button
    Then I should see the text "Please enter your main business activity"
    And I should see the text "Please enter your current annual sales turnover"
    And I should see the text "Please enter the questions or problems you want to discuss"
    And I should see the text "Please enter the crops these questions relate to"

  @destructive @EXP_011
  Scenario: Sending a meeting request to an expert
    When I open the "/browse-mentors" page
    And I start a meeting request with the first available expert
    And I pick the first open meeting slot
    And I click the "Confirm slot and proceed" button
    And I fill the FPO meeting request form
    And I click the "Send request to expert" button
    Then I should see the text "Session Requested"
    And I should see the text "Requested session details"

  @regression @mobile @EXP_012
  Scenario: Expert filters open in a sheet on mobile
    Given I am logged in as the "fpo" persona on a mobile screen
    When I open the "/browse-mentors" page
    And I click the "Filters" button
    Then I should see the dialog "Filters"
    And the "Clear all" button should be disabled
    When I click the "Show results" button
    Then the dialog "Filters" should be closed

  @regression @EXP_013
  Scenario: An unknown expert profile id never shows a booking card
    When I open the "/mentor/000000000000000000000000" page
    Then I should not see the text "Send request to expert"
