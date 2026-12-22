@fpo_user @knowledge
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
