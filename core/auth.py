"""Log personas in once and reuse the session (Playwright storage state).

Logging in through the UI for every test is slow and hammers the OTP service.
Instead each persona logs in once, its ``storage_state`` (cookies +
localStorage, which holds the redux-persisted auth tokens) is saved under
``.auth/<persona>.json``, and every test that needs that persona starts a new
browser context from the file. The file is reused for
``NEP_AUTH_STATE_TTL_MINUTES`` so local reruns skip login entirely.

Login itself is still covered end to end by ``features/common/auth/login.feature``.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import pytest
from playwright.sync_api import Browser

from config.settings import SETTINGS, Persona
from pages.common.login_page import LoginPage


class AuthManager:
    def __init__(self, browser: Browser, context_args: dict):
        self._browser = browser
        self._context_args = context_args
        SETTINGS.auth_state_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def require(persona_key: str) -> Persona:
        persona = SETTINGS.persona(persona_key)
        if not persona.configured:
            pytest.skip(
                f"Persona '{persona_key}' ({persona.description}) is not configured: "
                f"set {persona.env_prefix}_PHONE and {persona.env_prefix}_OTP in .env"
            )
        return persona

    def _state_path(self, persona: Persona) -> Path:
        # Keyed by env + phone so switching environments never reuses a session.
        return SETTINGS.auth_state_dir / f"{SETTINGS.env}-{persona.key}-{persona.phone}.json"

    def _is_fresh(self, path: Path) -> bool:
        if not path.exists():
            return False
        age_minutes = (time.time() - path.stat().st_mtime) / 60
        return age_minutes < SETTINGS.auth_state_ttl_minutes

    def storage_state(self, persona_key: str) -> str:
        persona = self.require(persona_key)
        path = self._state_path(persona)
        if self._is_fresh(path):
            return str(path)

        context = self._browser.new_context(**self._context_args)
        try:
            page = context.new_page()
            login = LoginPage(page)
            login.open()
            login.login(persona.phone, persona.otp)
            login.expect_logged_in()
            state = context.storage_state()
        finally:
            context.close()

        # Write atomically so parallel (xdist) workers never read half a file.
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(state))
        tmp.replace(path)
        return str(path)

    def refresh_storage_state(self, persona_key: str) -> str:
        path = self._state_path(self.require(persona_key))
        path.unlink(missing_ok=True)
        return self.storage_state(persona_key)

    @staticmethod
    def invalidate_all() -> None:
        for file in SETTINGS.auth_state_dir.glob("*.json"):
            file.unlink(missing_ok=True)
