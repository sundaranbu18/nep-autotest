@fpo_user @buyers @fpo
Feature: Buyers directory for FPO users
  FPO users browse vetted buyers, narrow them by crop, location and period,
  open a buyer-crop listing and send a connection request.
  Source: nep-liftoff-web app/presentation/Buyers, utils/surfaceAccess.ts

  Background:
    Given I am logged in as the "fpo" persona

  @smoke @BUY_001
  Scenario: FPO user reaches Buyers from the navigation
    When I choose "Buyers" in the navigation
    Then I should be on the "/buyers" page
    And I should see the heading "Find a vetted BUYER for your next growth move"
    And I should see the text "Browse verified buyers, filter by crop, location, and MOQ"
    And the buyers results heading should read "All Buyers"

  @regression @BUY_002
  Scenario: Every buyer card shows its key trade details
    When I open the "/buyers" page
    Then at least one buyer card should be listed
    And every buyer card should show a name, "MOQ" and "Procurement date"

  @regression @BUY_003
  Scenario: Searching by buyer name narrows the list and can be cleared
    When I open the "/buyers" page
    And I search buyers for the name on the first card
    Then every listed buyer should match the search
    And the buyers results heading should show a result count
    When I clear the buyer search
    Then the buyer search box should be empty
    And the buyers results heading should read "All Buyers"

  @regression @BUY_004
  Scenario: Searching for an unknown buyer shows the empty state
    When I open the "/buyers" page
    And I search buyers for "zzqx-no-such-buyer"
    Then I should see the text "No buyers found"
    And I should see the text "Try adjusting your search or filters."

  @regression @BUY_005
  Scenario: Ticking a crop filter narrows results and Clear all resets them
    When I open the "/buyers" page
    And I tick the first option in the "Crop" buyer filter
    Then the buyer filter badge should show 1 filter applied
    And the buyers results heading should show a result count
    And every listed buyer card should be for the ticked crop
    When I click the "Clear all" button
    Then no buyer filter should be ticked
    And the buyers results heading should read "All Buyers"

  @regression @BUY_006
  Scenario: Buyer filter groups are offered
    When I open the "/buyers" page
    Then the buyer filter groups "Crop, Sourcing Location, Procurement period" should be shown

  @regression @BUY_007
  Scenario: Clear all keeps the search text
    When I open the "/buyers" page
    And I search buyers for the name on the first card
    And I tick the first option in the "Crop" buyer filter
    And I click the "Clear all" button
    Then no buyer filter should be ticked
    And the buyer search box should still hold the searched name

  @regression @BUY_008
  Scenario: Opening a buyer card shows the buyer-crop detail page
    When I open the "/buyers" page
    And I open the first buyer card
    Then the URL should contain "/buyers/"
    And the buyer detail page should show the buyer name as the main heading
    And the buyer detail page should show its trade sections

  @regression @BUY_009
  Scenario: Back from a buyer detail returns to the listing
    When I open the "/buyers" page
    And I open the first buyer card
    And I click the "Back" button
    Then I should be on the "/buyers" page

  @regression @BUY_010
  Scenario: A buyer detail link can be reopened directly
    When I open the "/buyers" page
    And I open the first buyer card
    And I reload the page
    Then the buyer detail page should show the buyer name as the main heading

  @regression @BUY_011
  Scenario: An unknown crop for a buyer shows the unavailable message
    When I open the "/buyers" page
    And I open the first buyer card
    And I change the crop in the buyer URL to "NoSuchCrop"
    Then I should see the text "This buyer listing is no longer available."

  @regression @BUY_012
  Scenario: Connection request form is prefilled and validates required fields
    When I open a buyer listing I can still request
    And I click the "Send connection request" button
    Then I should see the dialog "Submit Connection Request"
    And the crop name and variety field should be prefilled and read-only
    When I submit the connection request form
    Then the connection request form should show 2 "This field is required" errors
    And the dialog "Submit Connection Request" should still be open

  @regression @BUY_013
  Scenario Outline: Available quantity must be a number with a unit
    When I open a buyer listing I can still request
    And I click the "Send connection request" button
    And I enter "<quantity>" as the available quantity
    And I choose today as the available-from date
    And I submit the connection request form
    Then the connection request form should show "Enter a number with kg, quintal or ton, e.g. 500 quintals"

    Examples:
      | quantity          |
      | ten               |
      | 10 abc            |
      | 10 quintalskdhk   |

  @regression @BUY_014
  Scenario: Available quantity strips unsupported characters
    When I open a buyer listing I can still request
    And I click the "Send connection request" button
    And I type "10KG @345" as the available quantity
    Then the available quantity should read "10KG 345"

  @regression @BUY_015
  Scenario: Available-from date cannot be in the past
    When I open a buyer listing I can still request
    And I click the "Send connection request" button
    Then the available-from date should not allow dates before today

  @regression @BUY_016
  Scenario: Only JPG or PNG photos are accepted
    When I open a buyer listing I can still request
    And I click the "Send connection request" button
    And I attach the file "sample_document.txt" as the crop photo
    Then I should see the text "Upload a JPG or PNG image"

  @regression @BUY_017
  Scenario: Closing the form discards what was typed
    When I open a buyer listing I can still request
    And I click the "Send connection request" button
    And I enter "500 quintals" as the available quantity
    And I close the connection request form
    And I click the "Send connection request" button
    Then the available quantity should be empty

  @destructive @BUY_018
  Scenario: Submitting a valid connection request
    When I open a buyer listing I can still request
    And I click the "Send connection request" button
    And I enter "500 quintals" as the available quantity
    And I choose today as the available-from date
    And I attach the file "sample_crop.png" as the crop photo
    And I enter "QA automation request" as additional information
    And I submit the connection request form
    Then I should see the dialog "Connection Request Submitted"
    And I should see the text "Next Steps & Action Plan"
    When I close the success dialog
    Then the buyer detail should show the request as sent today
    When I click the "Back" button
    Then the requested buyer card should show "Request sent"

  @regression @BUY_019
  Scenario: Accepted buyers reveal their contact details
    When I open the "/buyers" page
    And I open a buyer card with status "Accepted"
    Then the buyer contact card should be visible
    And I should see the text "Your request was accepted — reach out to the buyer directly."

  @regression @mobile @BUY_020
  Scenario: Buyers filters open in a bottom sheet on mobile
    Given I am logged in as the "fpo" persona on a mobile screen
    When I open the "/buyers" page
    And I click the "Open filters" button
    Then I should see the dialog "Filters"
    When I click the "Show results" button
    Then the dialog "Filters" should be closed
