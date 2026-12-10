
  Feature: User Login Functionality

    TC_001
    Scenario: Verify user can access the login page
      Given the user navigates to the website login page
      Then the Mobile number text input field should be displayed

    TC_002
    Scenario: Verify user can enter a mobile number
      Given user is on the guest page and able to see the mobile login field
      When the user enters a registered mobile number
      Then the mobile number should be accepted

    TC_003
    Scenario: Verify user can request an OTP
      Given the user is on the login page
      When the user enters a registered mobile number
      And the user clicks on the Send OTP button
      Then the OTP verification field should be displayed

    TC_004
    Scenario: Verify user can log in with a valid OTP
      Given the user has requested an OTP
      When the user enters a valid OTP
      And the user clicks on the Verify Mobile Number button
      Then the user should be logged in successfully
      And the application home page should be displayed

    TC_005
    Scenario: Verify login with an invalid OTP
      Given the user has requested an OTP
      When the user enters an invalid OTP
      And the user clicks on the Verify Mobile Number button
      Then an appropriate error message should be displayed
