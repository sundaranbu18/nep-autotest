@fpo_user @home @chat
Feature: Home — start a GenieAI conversation
  Every persona lands on /home: a hero, a composer, situation chips, stories
  and the conversation history sidebar (expanded on home).
  Source: nep-liftoff-web app/presentation/HomeLanding, ChatHistorySidebar

  Background:
    Given I am logged in as the "fpo" persona

  @smoke @HOME_001
  Scenario: Home shows the hero, composer and situation chips
    Then I should be on the "/home" page
    And the home hero should greet the user
    And the home composer should invite a business question
    And the situation chips "Cash is tight, Got a GST or legal notice, Need staff urgently, Lost a key customer, Grow my business" should be offered

  @regression @HOME_002
  Scenario: The home page explains how it works
    Then I should see the text "FROM A CHALLENGE TO A REAL PLAN"
    And I should see the heading "We understand your business"
    And I should see the heading "Connect right Experts who's solved it before"
    And I should see the heading "Get a practical action plan you can act on"
    And I should see the text "Backed by the Wadhwani Foundation"

  @regression @HOME_003
  Scenario: The Send button only appears once there is text
    Then I should not see the "Send" button
    When I type "   " into the home composer
    Then I should not see the "Send" button
    When I type "How do I price my product?" into the home composer
    Then I should see the "Send" button

  @regression @HOME_004
  Scenario: The character counter appears near the 2000 limit
    When I type 1900 characters into the home composer
    Then I should see the text "1900/2000"
    When I type 2100 characters into the home composer
    Then the home composer should hold 2000 characters

  @smoke @HOME_005
  Scenario: Asking from home opens a conversation with the question
    When I ask "How can I reduce my input costs for wheat farming?" from the home composer
    Then a conversation should open showing "How can I reduce my input costs for wheat farming?"
    And GenieAI should answer

  @regression @HOME_006
  Scenario: Tapping a situation chip starts a conversation with that text
    When I tap the "Cash is tight" situation chip
    Then a conversation should open showing "Cash is tight"

  @regression @HOME_007
  Scenario: Tapping a real story starts a conversation with its quote
    When I tap the real story starting "Got a GST notice"
    Then a conversation should open showing "Got a GST notice and my CA is on leave."

  @regression @HOME_008
  Scenario: The conversation sidebar is expanded on home
    Then the conversation sidebar should be expanded
    And I should see the text "Recent conversations"

  @regression @HOME_009
  Scenario: New chat on home focuses the composer
    When I open the "New chat" entry in the conversation sidebar
    Then I should be on the "/home" page
    And the home composer should be focused
