"""Diagnostics for the Suno Music integration."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.components.diagnostics import async_redact_data

from .const import DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

REDACT_KEYS: set[str] = {"base_url"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics data for a config entry."""
    bundle = hass.data[DOMAIN][entry.entry_id]
    coordinator = bundle["coordinator"]
    quota = coordinator.data

    payload: dict[str, Any] = {
        "config_entry": {
            "title": "Suno Music",
            "data": dict(entry.data),
            "version": entry.version,
        },
        "quota": {
            "credits_left": quota.credits_left if quota else None,
            "monthly_limit": quota.monthly_limit if quota else None,
            "credits_used": quota.credits_used if quota else None,
            "period": quota.period if quota else None,
            "fetched_at": quota.fetched_at.isoformat() if quota else None,
        },
    }
    return async_redact_data(payload, REDACT_KEYS)
