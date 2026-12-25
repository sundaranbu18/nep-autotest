@fpo_user @genie_chat @chat
Feature: GenieAI conversation
  The conversation page streams GenieAI answers, offers related questions,
  feedback, and side tabs with experts, live sessions and resources.
  Source: nep-liftoff-web app/pages/ChatPage, ThumbsDownPopup, TabPopup,
  LoaderTabsContainer, SearchResults

  Background:
    Given I am logged in as the "fpo" persona

  @regression @CHAT_001
  Scenario: An empty chat page is ready for a first question
    When I open the "/chat" page
    Then I should see the "New chat" button
    And the chat composer should be ready

  @smoke @CHAT_002
  Scenario: Asking a question streams an answer and assigns a conversation URL
    When I open the "/chat" page
    And I ask GenieAI "What documents do I need to register an FPO?"
    Then my question "What documents do I need to register an FPO?" should be shown
    And GenieAI should answer
    And the conversation should have its own URL
    And the conversation titled "What documents do I need to register an FPO?" should be listed

  @regression @CHAT_003
  Scenario: A follow-up question adds a second turn to the same conversation
    Given I have a GenieAI conversation about "How do I find buyers for my millets?"
    When I ask GenieAI "Which of those options needs the least money?"
    Then GenieAI should have answered 2 questions
    And the conversation URL should not change

  @regression @CHAT_004
  Scenario: Related questions can be asked with one click
    Given I have a GenieAI conversation about "How can my FPO get working capital?"
    When I click the first related question
    Then GenieAI should have answered 2 questions

  @regression @CHAT_005
  Scenario: Reloading a conversation restores the whole thread
    Given I have a GenieAI conversation about "How do I store onions to avoid losses?"
    When I reload the page
    Then my question "How do I store onions to avoid losses?" should be shown
    And GenieAI should have answered 1 questions

  @regression @CHAT_006
  Scenario: An unknown conversation id shows a not-available message
    When I open the "/chat/000000000000000000000000" page
    Then I should see the heading "The conversation is not available"
    When I click the "Go Home" button
    Then I should be on the "/home" page

  @regression @CHAT_007
  Scenario: Thumbs up marks the answer as liked
    Given I have a GenieAI conversation about "How do I price pulses for wholesale buyers?"
    When I give the answer a thumbs up
    Then the thumbs up button should be active

  @regression @CHAT_008
  Scenario: Thumbs down asks what went wrong before submitting
    Given I have a GenieAI conversation about "How do I apply for a mandi licence?"
    When I give the answer a thumbs down
    Then I should see the text "Tell us what went wrong"
    And the thumbs down reasons should be offered
    And the thumbs down Submit button should be disabled
    When I choose the thumbs down reason "Others"
    Then the thumbs down Submit button should be disabled
    When I describe the problem as "Automated test feedback"
    Then the thumbs down Submit button should be enabled
    When I submit the thumbs down feedback
    Then the thumbs down button should be active

  @regression @CHAT_009
  Scenario: Side tabs list experts, live sessions or resources for the answer
    Given I have a GenieAI conversation about "I need an expert to help with organic certification for my FPO"
    Then the answer should offer at least one side tab of "Experts, Live sessions, Resources"
    When I open the first side tab
    Then the side panel should list results for that tab

  @regression @CHAT_010
  Scenario: Home navigation returns home
    Given I have a GenieAI conversation about "How do I start a dairy business?"
    When I choose "Home" in the navigation
    Then I should be on the "/home" page

  @regression @CHAT_011
  Scenario: The conversation sidebar starts expanded and can be collapsed
    Given I have a GenieAI conversation about "How do I get a cold storage subsidy?"
    Then the conversation sidebar should be expanded
    When I collapse the conversation sidebar
    Then the conversation sidebar should be collapsed

  @regression @CHAT_012
  Scenario: A new conversation appears in recent conversations and can be reopened
    Given I have a GenieAI conversation about "How do I export turmeric to Europe?"
    When I open the "New chat" entry in the conversation sidebar
    And I search conversations for "export turmeric"
    And I open the conversation titled "How do I export turmeric to Europe?"
    Then my question "How do I export turmeric to Europe?" should be shown

  @regression @CHAT_013
  Scenario: Searching conversations with no match
    When I search conversations for "zzqx-no-such-conversation"
    Then I should see the text "No matching conversations"

  @destructive @CHAT_014
  Scenario: Deleting a conversation removes it from the history
    Given I have a GenieAI conversation about "Delete me: automated test conversation"
    When I open the "New chat" entry in the conversation sidebar
    And I delete the conversation titled "Delete me: automated test conversation"
    Then the conversation titled "Delete me: automated test conversation" should not be listed
