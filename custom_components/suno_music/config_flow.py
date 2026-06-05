"""Config flow for the Suno Music integration."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

import aiohttp
import voluptuous as vol
from homeassistant import config_entries

from .api import SunoApiClient, SunoError
from .const import CONF_BASE_URL, DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlowResult

_LOGGER = logging.getLogger(__name__)

USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_BASE_URL, default="http://localhost:3000"): str,
    }
)


def _normalize_url(url: str) -> str:
    return url.strip().rstrip("/").lower()


async def _probe_suno_api(base_url: str) -> None:
    """Validate connectivity by calling /api/get_limit. Raises SunoError on failure."""
    async with aiohttp.ClientSession() as session:
        client = SunoApiClient(base_url=base_url, session=session)
        await client.async_get_quota()


class SunoMusicConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the user-driven config flow for Suno Music."""

    VERSION = 1
    MINOR_VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            base_url = _normalize_url(user_input[CONF_BASE_URL])
            try:
                await _probe_suno_api(base_url)
            except SunoError:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error during Suno API probe")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(base_url)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Suno Music ({base_url})",
                    data={CONF_BASE_URL: base_url},
                )

        return self.async_show_form(
            step_id="user", data_schema=USER_SCHEMA, errors=errors
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            base_url = _normalize_url(user_input[CONF_BASE_URL])
            try:
                await _probe_suno_api(base_url)
            except SunoError:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error during Suno API reconfigure probe")
                errors["base"] = "unknown"
            else:
                return self.async_update_reload_and_abort(
                    self._get_reconfigure_entry(),
                    data={CONF_BASE_URL: base_url},
                    reason="reconfigure_successful",
                )

        return self.async_show_form(
            step_id="reconfigure", data_schema=USER_SCHEMA, errors=errors
        )
