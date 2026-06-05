"""Suno Music — Home Assistant integration entry point."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from .const import CONF_BASE_URL, DOMAIN, PLATFORMS

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Suno Music from a config entry."""
    import aiohttp

    from .api import SunoApiClient
    from .coordinator import SunoCoordinator

    session = aiohttp.ClientSession()
    client = SunoApiClient(base_url=entry.data[CONF_BASE_URL], session=session)
    coordinator = SunoCoordinator(hass, client, entry.entry_id)

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "client": client,
        "coordinator": coordinator,
        "session": session,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    _register_services(hass)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        bundle = hass.data[DOMAIN].pop(entry.entry_id, {})
        session = bundle.get("session")
        if session and not session.closed:
            await session.close()
    return unloaded


def _register_services(hass: HomeAssistant) -> None:
    """Register integration services. Idempotent — safe to call on multiple entries."""
    if hass.services.has_service(DOMAIN, "generate_music"):
        return

    import voluptuous as vol
    from homeassistant.core import ServiceCall, SupportsResponse

    from .services import (
        handle_custom_generate,
        handle_generate_lyrics,
        handle_generate_music,
        handle_get_song_info,
        handle_refresh_quota,
    )

    hass.services.async_register(
        DOMAIN,
        "generate_music",
        handle_generate_music,
        schema=vol.Schema(
            {
                vol.Required("prompt"): str,
                vol.Optional("make_instrumental", default=False): bool,
                vol.Optional("config_entry_id"): str,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        "custom_generate",
        handle_custom_generate,
        schema=vol.Schema(
            {
                vol.Required("prompt"): str,
                vol.Required("tags"): str,
                vol.Required("title"): str,
                vol.Optional("make_instrumental", default=False): bool,
                vol.Optional("config_entry_id"): str,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        "generate_lyrics",
        handle_generate_lyrics,
        schema=vol.Schema(
            {
                vol.Required("prompt"): str,
                vol.Optional("config_entry_id"): str,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        "get_song_info",
        handle_get_song_info,
        schema=vol.Schema(
            {
                vol.Required("song_id"): str,
                vol.Optional("config_entry_id"): str,
            }
        ),
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        "refresh_quota",
        handle_refresh_quota,
        schema=vol.Schema(
            {
                vol.Optional("config_entry_id"): str,
            }
        ),
    )
