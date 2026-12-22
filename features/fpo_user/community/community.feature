@fpo_user @community
Feature: Community Network
  Founders who completed a cohort explore other founders, filter them, and
  manage connection requests across Explore / My Connections / Requests
  received / Sent. The active tab lives in the URL (?tab=...).
  Source: nep-liftoff-web app/presentation/Community

  Background:
    Given I am logged in as the "cohort_completed" persona

  @smoke @COM_001
  Scenario: Community Network opens on Explore from the navigation
    When I choose "Community Network" in the navigation
    Then I should be on the "/community" page
    And I should see the heading "Community Network"
    And I should see the text "Connect with founders and business leaders"
    And the "Explore" community tab should be selected

  @regression @COM_002
  Scenario Outline: Each tab is reachable by deep link
    When I open the "/community?tab=<key>" page
    Then the "<tab>" community tab should be selected

    Examples:
      | key         | tab               |
      | explore     | Explore           |
      | connections | My Connections    |
      | received    | Requests received |
      | sent        | Sent              |

  @regression @COM_003
  Scenario: An unknown tab falls back to Explore
    When I open the "/community?tab=foo" page
    Then the "Explore" community tab should be selected

  @regression @COM_004
  Scenario Outline: Switching tabs updates the URL without adding history
    When I open the "/community" page
    And I select the "<tab>" community tab
    Then the URL should contain "tab=<key>"

    Examples:
      | tab               | key         |
      | My Connections    | connections |
      | Requests received | received    |
      | Sent              | sent        |

  @regression @COM_005
  Scenario: Explore cards show the founder's details and actions
    When I open the "/community?tab=explore" page
    Then at least one founder card should be listed
    # Sector is optional on a founder's profile, so it is not asserted.
    And every founder card should show "Location" and "Company size"
    And every Explore card should offer "View profile"

  @regression @COM_006
  Scenario: Searching needs at least 3 characters
    When I open the "/community?tab=explore" page
    And I search the community for "ab"
    Then I should not see the "Clear all filters" button
    When I search the community for the first founder's name
    Then every founder card should match the community search
    And I should see the "Clear all filters" button

  @regression @COM_007
  Scenario: Searching for an unknown founder shows the empty state
    When I open the "/community?tab=explore" page
    And I search the community for "zzqx-no-such-founder"
    Then I should see the text "No founders found"
    And I should see the text "Try adjusting your search or filters"

  @regression @COM_008
  Scenario: City stays disabled until a State is chosen
    When I open the "/community?tab=explore" page
    Then the "City" community filter should be disabled
    When I pick the first option of the "State" community filter
    Then the "City" community filter should be enabled
    When I pick the first option of the "City" community filter
    And I reset the "State" community filter
    Then the "City" community filter should show no selection

  @regression @COM_009
  Scenario Outline: Explore can be filtered by <filter>
    When I open the "/community?tab=explore" page
    And I pick the first option of the "<filter>" community filter
    Then the "<filter>" community filter should show the picked option
    And I should see the "Clear all filters" button
    When I click the "Clear all filters" button
    Then the "<filter>" community filter should show no selection
    And I should not see the "Clear all filters" button

    Examples:
      | filter  |
      | Sector  |
      | Revenue |
      | State   |

  @regression @COM_010
  Scenario: View profile opens the founder profile and Back keeps the tab
    When I open the "/community?tab=explore" page
    And I open the profile of the first founder card
    Then the URL should contain "/community/profile/"
    And the community profile should show the founder's name
    And I should see the heading "Company Details"
    When I click the "Back to Community" button
    Then the URL should contain "tab=explore"
    And the "Explore" community tab should be selected

  @regression @COM_011
  Scenario: A community profile opened directly goes back to Explore
    When I open the "/community?tab=explore" page
    And I open the profile of the first founder card
    And I reload the page
    And I click the "Back to Community" button
    Then I should be on the "/community" page
    And the "Explore" community tab should be selected

  @regression @COM_012
  Scenario: My Connections show contact details with copy buttons
    When I open the "/community?tab=connections" page
    Then each connection card should show a contact with a "Copy" button

  @regression @COM_013
  Scenario: Received requests offer Accept and Decline
    When I open the "/community?tab=received" page
    Then each received request card should offer "Accept" and "Decline"

  @regression @COM_014
  Scenario: Sent requests offer Withdraw
    When I open the "/community?tab=sent" page
    Then each sent request card should offer "Withdraw"

  @destructive @COM_015
  Scenario: Connect now sends a request that appears under Sent
    When I open the "/community?tab=explore" page
    And I connect with the first founder I am not yet connected to
    Then that founder's card should show a disabled "Request sent" button
    And I should see the text "Once your connection request is accepted"
    When I select the "Sent" community tab
    Then that founder should be listed

  @destructive @COM_016
  Scenario: Withdrawing a sent request makes the founder connectable again
    Given I have a pending community request to a founder
    When I open the "/community?tab=sent" page
    And I withdraw the request to that founder
    Then that founder should not be listed
    When I reload the page
    Then that founder should not be listed

  @destructive @COM_017
  Scenario: Declining a received request only hides it until reload
    When I open the "/community?tab=received" page
    And I decline the first received request
    Then that founder should not be listed
    When I reload the page
    Then that founder should be listed
