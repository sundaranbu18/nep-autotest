@fpo_user
Feature: Buyers Page End-to-End Validation

  @BUYER_E2E
  Scenario: Verify Buyers listing, search, filters, buyer details and connection request

    # 1. Buyers Listing Page
    Given FPO user is logged in
    When FPO user navigates to the Buyers listing page
    Then Buyers listing page should be displayed
    And all buyer listing details should be displayed
    And the required legacy buyer records should be available

    # 2. Buyers Search Functionality
    When FPO user searches for buyer "Pratibha Kaleli"
    Then matching buyer details should be displayed
    And buyer search functionality should work correctly

    # 3. Filters Validation
    When FPO user validates all available filter checkboxes individually
    Then buyer listings should update according to selected filters
    When FPO user clicks the Clear All button
    Then all selected filters should be cleared
    When FPO user clears buyer search criteria
    Then buyer search criteria should be cleared
    And original buyer listings should be restored

    # 4. Accepted Buyer Details
    When FPO user opens accepted buyer "Padmananda Kaleli" from All Buyers
    Then all accepted buyer details should be displayed
    When FPO user clicks the Back button
    Then Buyers listing page should be displayed

    # 5. Request Sent Buyer Details
    When FPO user opens request-sent buyer "Pratibha Kaleli" from All Buyers
    Then all request sent buyer details should be displayed
    When FPO user clicks the Back button
    Then Buyers listing page should be displayed

    # 6. Send Connection Request - Priya K
    When FPO user opens buyer "Priya K"
    Then all Priya K buyer details should be displayed
    And existing connection request status should be displayed
    When FPO user clicks the Send Connection Request button
    And FPO user clicks Submit Connection Request without entering details
    Then mandatory field validation messages should be displayed

    When FPO user verifies the prefilled crop name and variety
    And FPO user enters available quantity "500" quintals
    And FPO user selects today's date in Available From
    And FPO user uploads a sample image attachment
    And FPO user enters additional information "QA testing"
    Then all connection request information should be displayed correctly

    When FPO user closes the connection request without submitting
    Then the existing request status should remain unchanged
    When FPO user navigates back to the Home page
    Then FPO user should be on the Home page
