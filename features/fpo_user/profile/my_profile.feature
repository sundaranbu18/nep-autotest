@fpo_user @profile
Feature: My Profile
  "My Profile" (/language-selection) shows identity fields read-only and lets
  the user edit business details and the preferred language.
  Source: nep-liftoff-web app/presentation/auth/LanguageSelection
  (FPO-specific field checks live in fpo_my_profile.feature)

  Background:
    Given I am logged in as the "fpo" persona

  @smoke @PRO_001
  Scenario: My Profile opens from the avatar menu
    When I open My Profile from the avatar menu
    Then I should be on the "/language-selection" page
    And I should see the heading "My Profile"
    And I should see the text "Update your profile information and language preferences."

  @regression @PRO_002
  Scenario: Identity fields are read-only
    When I open the "/language-selection" page
    Then the profile fields "#firstName, #lastName, #email" should be read-only
    And the profile phone field should be read-only

  @regression @PRO_003
  Scenario: The preferred language and Save Profile are available
    When I open the "/language-selection" page
    Then the profile language selector should be shown
    And I should see the "Save Profile" button

  @destructive @PRO_004
  Scenario: Saving the profile unchanged confirms the update
    When I open the "/language-selection" page
    And I wait for my profile details to load
    And I click the "Save Profile" button
    Then I should see the text "Profile updated successfully!"

  @regression @PRO_005
  Scenario: Back leaves My Profile
    When I open the "/browse-mentors" page
    And I open My Profile from the avatar menu
    And I click the profile back arrow
    Then I should be on the "/browse-mentors" page
