@self_serve_user @knowledge
Feature: Knowledge library for self-serve users
  The knowledge library is an embedded site; non-FPO users get the general one.
  Source: nep-liftoff-web app/presentation/KnowledgeResource

  @regression @KNOW_002
  Scenario: A non-FPO user gets the general knowledge library
    Given I am logged in as the "entrepreneur" persona
    When I open the "/knowledge" page
    Then the "Knowledge Resource" embedded page should load from a URL not containing "fpo-library"
