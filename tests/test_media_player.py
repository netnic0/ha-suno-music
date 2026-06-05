"""Integration tests for the Suno Music media player platform."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from custom_components.suno_music.const import DOMAIN, EVENT_SONG_GENERATED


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


async def test_media_player_initial_state_is_idle(hass, mock_config_entry, mock_quota):
    await _setup(hass, mock_config_entry, mock_quota)
    state = hass.states.get("media_player.suno_player")
    assert state is not None
    assert state.state == "idle"


async def test_update_last_song_fires_state_change(hass, mock_config_entry, mock_quota):
    await _setup(hass, mock_config_entry, mock_quota)

    bundle = hass.data[DOMAIN][mock_config_entry.entry_id]
    player = bundle["media_player"]
    player.update_last_song(
        song_id="abc-123",
        title="Test Song",
        audio_url="https://cdn.suno.ai/abc-123.mp3",
    )
    await hass.async_block_till_done()

    state = hass.states.get("media_player.suno_player")
    assert state.attributes.get("last_song_id") == "abc-123"
    assert state.attributes.get("last_audio_url") == "https://cdn.suno.ai/abc-123.mp3"


async def test_play_media_sets_playing_state(hass, mock_config_entry, mock_quota):
    await _setup(hass, mock_config_entry, mock_quota)

    await hass.services.async_call(
        "media_player",
        "play_media",
        {
            "entity_id": "media_player.suno_player",
            "media_content_id": "https://cdn.suno.ai/test.mp3",
            "media_content_type": "music",
        },
        blocking=True,
    )
    await hass.async_block_till_done()

    state = hass.states.get("media_player.suno_player")
    assert state.state == "playing"
    assert state.attributes.get("last_audio_url") == "https://cdn.suno.ai/test.mp3"
