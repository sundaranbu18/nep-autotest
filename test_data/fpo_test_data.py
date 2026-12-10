"""FPO persona data. Credentials come from config (NEP_FPO_PHONE / NEP_FPO_OTP)."""

from config.settings import SETTINGS

_FPO = SETTINGS.persona("fpo")

FPO_MOBILE_NUMBER = _FPO.phone
FPO_VALID_OTP = _FPO.otp
FPO_INVALID_OTP = SETTINGS.invalid_otp
