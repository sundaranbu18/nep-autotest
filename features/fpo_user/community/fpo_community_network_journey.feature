@fpo_user
Feature: Community Network Page End-to-End Validation

  @COMMUNITY_NETWORK
  Scenario: Verify Community Network functionality

    Given FPO user is logged in

    # 1. Community Network Navigation
    When FPO user clicks on the Community Network menu
    Then Community Network page should be displayed

    # 2. Explore Page
    When FPO user opens the Explore page
    Then community users should be displayed
    And each community user card should display:
      | Community User Name |
      | Company Name        |
      | Location            |
      | Sector              |
      | Company Size        |

    # 3. View Profile Functionality
    When FPO user clicks View Profile for the first community user
    Then selected community user details should be displayed
    When FPO user clicks the Back button
    Then Explore page should be displayed

    When FPO user clicks View Profile for the second community user
    Then selected community user details should be displayed
    When FPO user clicks the Back button
    Then Explore page should be displayed

    # 4. Request and Connected Buttons
    # Verify existing states only; do not send or withdraw requests.
    Then Request and Connected buttons should be displayed
    And Request and Connected button functionality should be verified

    # 5. My Connections
    When FPO user opens My Connections
    Then connected community users should be displayed
    And FPO user should be able to view community user details

    # 6. Requests Received
    When FPO user opens the Requests Received tab
    Then received connection requests should be displayed
    And received community user details should be verified

    # 7. Requests Sent
    When FPO user opens the Sent tab
    Then sent connection requests should be displayed
    And sent community user functionality should be verified

    Then all requested community user card fields should be present

  @COMMUNITY_CONNECT
  Scenario: Verify Connect functionality from Explore
    Given FPO user is logged in
    When FPO user opens the Community Network Explore tab
    And FPO user connects to the designated community test profile
    Then a connection request should be sent to the designated profile
    When FPO user opens the Sent tab
    Then the designated profile should be listed as a sent request

  @COMMUNITY_WITHDRAW
  Scenario: Verify withdrawing a request from Sent
    Given FPO user is logged in
    And a pending request to the designated test profile exists
    When FPO user opens the Sent tab
    Then the designated profile should be listed as a sent request
    When FPO user withdraws the designated profile request
    Then the designated profile should no longer be listed under Sent
    And the designated profile should be available to connect again on Explore