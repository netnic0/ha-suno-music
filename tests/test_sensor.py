"""Integration tests for the Suno Music sensor platform."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from custom_components.suno_music.const import DOMAIN


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


async def _setup(hass, mock_config_entry, mock_quota):
    mock_config_entry.add_to_hass(hass)
    with patch(
        "custom_components.suno_music.coordinator.SunoCoordinator._async_update_data",
        new=AsyncMock(return_value=mock_quota),
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()


async def test_credits_left_sensor_state(hass, mock_config_entry, mock_quota):
    await _setup(hass, mock_config_entry, mock_quota)
    state = hass.states.get("sensor.suno_music_credits_left")
    assert state is not None
    assert state.state == "50"


async def test_monthly_limit_sensor_state(hass, mock_config_entry, mock_quota):
    await _setup(hass, mock_config_entry, mock_quota)
    state = hass.states.get("sensor.suno_music_monthly_limit")
    assert state is not None
    assert state.state == "100"


async def test_credits_used_sensor_state(hass, mock_config_entry, mock_quota):
    await _setup(hass, mock_config_entry, mock_quota)
    state = hass.states.get("sensor.suno_music_credits_used")
    assert state is not None
    assert state.state == "50"


async def test_sensor_extra_attributes_contain_period(hass, mock_config_entry, mock_quota):
    await _setup(hass, mock_config_entry, mock_quota)
    state = hass.states.get("sensor.suno_music_credits_left")
    assert state.attributes.get("period") == "monthly"
    assert "last_refreshed" in state.attributes
