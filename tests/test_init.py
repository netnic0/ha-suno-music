"""Integration tests for async_setup_entry / async_unload_entry."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from custom_components.suno_music.const import DOMAIN


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


async def test_setup_entry_creates_coordinator(hass, mock_config_entry, mock_quota):
    """async_setup_entry stores a coordinator with fresh quota data."""
    mock_config_entry.add_to_hass(hass)

    with patch(
        "custom_components.suno_music.coordinator.SunoCoordinator._async_update_data",
        new=AsyncMock(return_value=mock_quota),
    ):
        result = await hass.config_entries.async_setup(mock_config_entry.entry_id)

    assert result is True
    bundle = hass.data[DOMAIN][mock_config_entry.entry_id]
    assert bundle["coordinator"].data == mock_quota
    assert "client" in bundle
    assert "media_player" in bundle


async def test_unload_entry(hass, mock_config_entry, mock_quota):
    """async_unload_entry removes domain data and closes the aiohttp session."""
    mock_config_entry.add_to_hass(hass)

    with patch(
        "custom_components.suno_music.coordinator.SunoCoordinator._async_update_data",
        new=AsyncMock(return_value=mock_quota),
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)

    result = await hass.config_entries.async_unload(mock_config_entry.entry_id)
    assert result is True
    assert mock_config_entry.entry_id not in hass.data.get(DOMAIN, {})


async def test_setup_entry_raises_config_entry_not_ready_on_failure(
    hass, mock_config_entry
):
    """A SunoError during first refresh raises ConfigEntryNotReady (HA retries)."""
    from homeassistant.exceptions import ConfigEntryNotReady

    from custom_components.suno_music.api.exceptions import SunoConnectionError

    mock_config_entry.add_to_hass(hass)

    with patch(
        "custom_components.suno_music.coordinator.SunoCoordinator._async_update_data",
        new=AsyncMock(side_effect=SunoConnectionError("refused")),
    ):
        with pytest.raises(ConfigEntryNotReady):
            await hass.config_entries.async_setup(mock_config_entry.entry_id)
