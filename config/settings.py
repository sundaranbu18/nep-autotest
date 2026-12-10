"""Central, environment-driven configuration for the NEP Liftoff E2E suite.

Every value can be overridden with an environment variable (or a local
``.env`` file, see ``.env.example``). Nothing environment-specific should be
hard-coded in page objects or step definitions — read it from ``SETTINGS``.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional

import yaml
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env", override=False)

_ENVIRONMENTS_FILE = Path(__file__).with_name("environments.yaml")


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    return int(value) if value and value.strip() else default


@dataclass(frozen=True)
class Persona:
    """A login identity used by the suite (phone + OTP on the dev backend)."""

    key: str
    description: str
    phone: Optional[str]
    otp: Optional[str]

    @property
    def configured(self) -> bool:
        return bool(self.phone and self.otp)

    @property
    def env_prefix(self) -> str:
        return f"NEP_{self.key.upper()}"


# key -> description. Credentials come from NEP_<KEY>_PHONE / NEP_<KEY>_OTP.
PERSONA_DESCRIPTIONS: Dict[str, str] = {
    "fpo": "STUDENT with active profile FPO_USER (Buyers, LMS Dashboard)",
    "institute": "STUDENT with active profile INSTITUTE_USER (Service Providers)",
    "cohort_completed": "STUDENT who completed a cohort (Community Network)",
    "entrepreneur": "Self-serve STUDENT with no cohort/institute profile",
    "new_user": "Unregistered number that lands on Complete Profile",
}

# Persona defaults for the shared dev backend. These are the dev-only fixed
# test credentials already used by this suite; override them in .env.
# The dev FPO account has also completed its cohort, so it doubles as the
# Community persona until a dedicated account is configured.
_PERSONA_DEFAULTS = {
    "fpo": ("4500045000", "2806"),
    "cohort_completed": ("4500045000", "2806"),
}


def _load_persona(key: str) -> Persona:
    default_phone, default_otp = _PERSONA_DEFAULTS.get(key, (None, None))
    prefix = f"NEP_{key.upper()}"
    return Persona(
        key=key,
        description=PERSONA_DESCRIPTIONS[key],
        phone=os.getenv(f"{prefix}_PHONE", default_phone),
        otp=os.getenv(f"{prefix}_OTP", default_otp),
    )


@dataclass(frozen=True)
class Settings:
    env: str
    base_url: str
    lms_host_prefix: str
    language: str
    invalid_otp: str
    default_timeout_ms: int
    navigation_timeout_ms: int
    chat_response_timeout_ms: int
    slow_mo_ms: int
    highlight: bool
    browser_channel: str
    headed: bool
    auth_state_dir: Path
    auth_state_ttl_minutes: int
    allow_destructive: bool
    personas: Dict[str, Persona] = field(default_factory=dict)

    def url(self, path: str = "") -> str:
        """Absolute, language-prefixed URL, e.g. url('/buyers') -> .../en/buyers."""
        path = path if path.startswith("/") else f"/{path}" if path else ""
        return f"{self.base_url.rstrip('/')}/{self.language}{path}"

    def persona(self, key: str) -> Persona:
        try:
            return self.personas[key]
        except KeyError as exc:
            raise KeyError(
                f"Unknown persona {key!r}. Known: {sorted(self.personas)}"
            ) from exc


def load_settings() -> Settings:
    env = os.getenv("NEP_ENV", "dev")
    environments = yaml.safe_load(_ENVIRONMENTS_FILE.read_text()) or {}
    if env not in environments:
        raise ValueError(
            f"NEP_ENV={env!r} is not defined in {_ENVIRONMENTS_FILE.name}; "
            f"choose one of {sorted(environments)}"
        )
    env_config = environments[env]

    return Settings(
        env=env,
        base_url=os.getenv("NEP_BASE_URL", env_config["base_url"]),
        lms_host_prefix=os.getenv(
            "NEP_LMS_HOST_PREFIX", env_config.get("lms_host_prefix", "https://lms.")
        ),
        language=os.getenv("NEP_LANG", "en"),
        invalid_otp=os.getenv("NEP_INVALID_OTP", "1234"),
        default_timeout_ms=_env_int("NEP_DEFAULT_TIMEOUT_MS", 15_000),
        navigation_timeout_ms=_env_int("NEP_NAVIGATION_TIMEOUT_MS", 60_000),
        chat_response_timeout_ms=_env_int("NEP_CHAT_RESPONSE_TIMEOUT_MS", 90_000),
        slow_mo_ms=_env_int("NEP_SLOW_MO_MS", 0),
        highlight=_env_bool("NEP_HIGHLIGHT", False),
        # "chrome" runs the installed Google Chrome; empty uses Playwright's
        # bundled Chromium. --browser-channel on the command line wins.
        browser_channel=os.getenv("NEP_BROWSER_CHANNEL", "chrome").strip(),
        headed=_env_bool("NEP_HEADED", False),
        auth_state_dir=ROOT_DIR / os.getenv("NEP_AUTH_STATE_DIR", ".auth"),
        auth_state_ttl_minutes=_env_int("NEP_AUTH_STATE_TTL_MINUTES", 60),
        # Scenarios tagged @destructive change shared backend data (send or
        # withdraw a connection request, save a profile). Off unless opted in,
        # and never allowed against prod.
        allow_destructive=_env_bool("NEP_ALLOW_DESTRUCTIVE", False)
        and not env_config.get("read_only", False),
        personas={key: _load_persona(key) for key in PERSONA_DESCRIPTIONS},
    )


SETTINGS = load_settings()
