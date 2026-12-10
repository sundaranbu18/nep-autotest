class LoginLocators:
    """Login (/login) + OTP dialog. Ids come from PhoneLogin in nep-liftoff-web."""

    PHONE_NUMBER_FIELD = "#login-phone"
    OTP_FIELD = "#login-otp"
    TERMS_CHECKBOX = '[role="checkbox"]'
    SEND_OTP_BUTTON = "Send OTP"
    VERIFY_OTP_BUTTON = "Verify mobile number"
    PROFILE_ICON = "button.profile_container"
    LOGOUT_MENU_ITEM = "Logout"
    INVALID_OTP_MESSAGE = "Invalid OTP. Please try again"
