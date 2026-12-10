@knowledge
Feature: Knowledge library
  The knowledge library is an embedded site; FPO users get the FPO library.
  Source: nep-liftoff-web app/presentation/KnowledgeResource

  @smoke @KNOW_001
  Scenario: FPO user opens the FPO knowledge library
    Given I am logged in as the "fpo" persona
    When I choose "Knowledge library" in the navigation
    Then I should be on the "/knowledge" page
    And the "Knowledge Resource" embedded page should load from a URL containing "fpo-library"
    And the "Knowledge library" navigation item should be active

  @regression @KNOW_002
  Scenario: A non-FPO user gets the general knowledge library
    Given I am logged in as the "entrepreneur" persona
    When I open the "/knowledge" page
    Then the "Knowledge Resource" embedded page should load from a URL not containing "fpo-library"
