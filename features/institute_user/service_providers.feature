@institute_user @service_providers
Feature: Service Providers directory for institute users
  INSTITUTE_USER students browse vetted service providers by category and
  send a connection request from the provider profile.
  Source: nep-liftoff-web app/presentation/ServiceProviders

  Background:
    Given I am logged in as the "institute" persona

  @smoke @SP_001
  Scenario: Institute user opens Service Providers from the navigation
    When I choose "Service Providers" in the navigation
    Then I should be on the "/service-providers" page
    And I should see the heading "Find a vetted service provider for your next growth move"
    And I should see the heading "All service providers"
    And I should see the text "providers found"

  @regression @SP_002
  Scenario: Choosing a category narrows the list to that category
    When I open the "/service-providers" page
    And I choose the first service provider category
    Then I should see the heading "Results"
    And every service provider row should be tagged with the chosen category
    When I click the "Any" button
    Then I should see the heading "All service providers"

  @regression @SP_003
  Scenario: Searching by provider name
    When I open the "/service-providers" page
    And I search service providers for the name of the first row
    Then I should see the heading "Results"
    And every service provider row should match the search
    When I click the "Clear search" button
    Then I should see the heading "All service providers"

  @regression @SP_004
  Scenario: Searching for an unknown provider shows the empty state
    When I open the "/service-providers" page
    And I search service providers for "zzqx-no-such-provider"
    Then I should see the text "No service providers found"
    And I should see the text "Try adjusting your search or category."

  @regression @SP_005
  Scenario: Expanding a provider row shows About, Services offered and Pricing
    When I open the "/service-providers" page
    And I expand the first service provider row
    Then the first service provider row should be expanded
    And I should see the text "About"
    And I should see the text "Services offered"
    And I should see the text "Custom / on request"

  @regression @SP_006
  Scenario: Load more fetches the next page of providers
    When I open the "/service-providers" page
    Then loading more service providers should add rows when more exist

  @regression @SP_007
  Scenario: Opening a provider profile and going back
    When I open the "/service-providers" page
    And I open the full profile of the first service provider
    Then the URL should contain "/service-providers/"
    And the service provider profile should show the provider name as the main heading
    When I click the "Back to providers" button
    Then I should be on the "/service-providers" page

  @regression @SP_008
  Scenario: The connect form requires consent before it can be sent
    When I open a service provider I have not contacted yet
    Then the "Send connection request" button should be disabled
    When I tick the service provider consent box
    Then the "Send connection request" button should be enabled

  @regression @SP_009
  Scenario: The connect form validates required fields
    When I open a service provider I have not contacted yet
    And I tick the service provider consent box
    And I click the "Send connection request" button
    Then I should see 4 service provider "This field is required" errors

  @regression @SP_010
  Scenario: The connect form rejects an invalid website
    When I open a service provider I have not contacted yet
    And I fill the service provider form with website "not a url"
    And I tick the service provider consent box
    And I click the "Send connection request" button
    Then I should see the text "Enter a valid website URL"

  @destructive @SP_011
  Scenario: Sending a valid connection request
    When I open a service provider I have not contacted yet
    And I fill the service provider form with website "example.com"
    And I tick the service provider consent box
    And I click the "Send connection request" button
    Then I should see the text "Connection request has been sent!"
    When I click the "Back to providers" button
    Then the contacted service provider row should show "Request sent"
