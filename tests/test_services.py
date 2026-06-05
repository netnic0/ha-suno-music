"""Integration tests for the Suno Music service handlers."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from custom_components.suno_music.api.models import SongInfo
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


async def test_generate_music_fires_event_when_ready(hass, mock_config_entry, mock_quota, mock_song):
    await _setup(hass, mock_config_entry, mock_quota)

    received_events = []
    hass.bus.async_listen(EVENT_SONG_GENERATED, lambda e: received_events.append(e))

    pending = SongInfo(
        id="abc-123", title="", status="submitted", audio_url=None,
        image_url=None, lyric=None, prompt="happy jazz", style=None,
        duration=None, created_at=None,
    )

    with (
        patch(
            "custom_components.suno_music.api.client.SunoApiClient.async_generate",
            new=AsyncMock(return_value=[pending]),
        ),
        patch(
            "custom_components.suno_music.api.client.SunoApiClient.async_poll_until_ready",
            new=AsyncMock(return_value=[mock_song]),
        ),
    ):
        await hass.services.async_call(
            DOMAIN,
            "generate_music",
            {"prompt": "happy jazz"},
            blocking=True,
        )
        await hass.async_block_till_done()

    assert len(received_events) == 1
    assert received_events[0].data["song_id"] == "abc-123"
    assert received_events[0].data["audio_url"] == mock_song.audio_url


async def test_generate_music_skips_event_when_no_audio_url(
    hass, mock_config_entry, mock_quota, mock_song_pending
):
    await _setup(hass, mock_config_entry, mock_quota)

    received_events = []
    hass.bus.async_listen(EVENT_SONG_GENERATED, lambda e: received_events.append(e))

    with (
        patch(
            "custom_components.suno_music.api.client.SunoApiClient.async_generate",
            new=AsyncMock(return_value=[mock_song_pending]),
        ),
        patch(
            "custom_components.suno_music.api.client.SunoApiClient.async_poll_until_ready",
            new=AsyncMock(return_value=[mock_song_pending]),
        ),
    ):
        await hass.services.async_call(
            DOMAIN,
            "generate_music",
            {"prompt": "sad ballad"},
            blocking=True,
        )
        await hass.async_block_till_done()

    assert len(received_events) == 0


async def test_get_song_info_returns_service_response(hass, mock_config_entry, mock_quota, mock_song):
    await _setup(hass, mock_config_entry, mock_quota)

    with patch(
        "custom_components.suno_music.api.client.SunoApiClient.async_get_songs",
        new=AsyncMock(return_value=[mock_song]),
    ):
        response = await hass.services.async_call(
            DOMAIN,
            "get_song_info",
            {"song_id": "abc-123"},
            blocking=True,
            return_response=True,
        )

    assert response["id"] == "abc-123"
    assert response["audio_url"] == mock_song.audio_url
    assert response["title"] == mock_song.title


async def test_refresh_quota_triggers_coordinator_refresh(
    hass, mock_config_entry, mock_quota
):
    await _setup(hass, mock_config_entry, mock_quota)

    with patch(
        "custom_components.suno_music.coordinator.SunoCoordinator._async_update_data",
        new=AsyncMock(return_value=mock_quota),
    ) as mock_update:
        await hass.services.async_call(
            DOMAIN,
            "refresh_quota",
            {},
            blocking=True,
        )
        await hass.async_block_till_done()

    mock_update.assert_called_once()
