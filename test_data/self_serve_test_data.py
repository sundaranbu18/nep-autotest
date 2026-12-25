"""Self-serve persona data. Credentials come from config (NEP_ENTREPRENEUR_PHONE / NEP_ENTREPRENEUR_OTP)."""

from config.settings import SETTINGS

_SELF_SERVE = SETTINGS.persona("entrepreneur")

SELF_SERVE_MOBILE_NUMBER = _SELF_SERVE.phone
SELF_SERVE_VALID_OTP = _SELF_SERVE.otp
SELF_SERVE_INVALID_OTP = SETTINGS.invalid_otp
