"""Institute persona data. Credentials come from config (NEP_INSTITUTE_PHONE / NEP_INSTITUTE_OTP)."""

from config.settings import SETTINGS

_INSTITUTE = SETTINGS.persona("institute")

INSTITUTE_MOBILE_NUMBER = _INSTITUTE.phone
INSTITUTE_VALID_OTP = _INSTITUTE.otp
INSTITUTE_INVALID_OTP = SETTINGS.invalid_otp
