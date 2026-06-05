"""Tests for the Suno API client."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.suno_music.api.client import SunoApiClient
from custom_components.suno_music.api.exceptions import SunoApiError, SunoConnectionError
from custom_components.suno_music.api.models import QuotaInfo, SongInfo


@pytest.fixture
def mock_session():
    return MagicMock()


@pytest.fixture
def client(mock_session):
    return SunoApiClient(base_url="http://localhost:3000", session=mock_session)


def _make_response(data, status=200):
    resp = AsyncMock()
    resp.status = status
    resp.json = AsyncMock(return_value=data)
    resp.text = AsyncMock(return_value="error")
    resp.__aenter__ = AsyncMock(return_value=resp)
    resp.__aexit__ = AsyncMock(return_value=False)
    return resp


class TestAsyncGetQuota:
    async def test_returns_quota_info(self, client, mock_session):
        mock_session.get.return_value = _make_response(
            {"credits_left": 50, "period": "monthly", "monthly_limit": 100, "monthly_usage": 50}
        )
        quota = await client.async_get_quota()
        assert isinstance(quota, QuotaInfo)
        assert quota.credits_left == 50
        assert quota.credits_used == 50

    async def test_raises_on_4xx(self, client, mock_session):
        mock_session.get.return_value = _make_response({}, status=401)
        with pytest.raises(SunoApiError):
            await client.async_get_quota()


class TestAsyncGenerate:
    async def test_returns_song_list(self, client, mock_session):
        mock_session.post.return_value = _make_response(
            [{"id": "abc", "title": "Test", "status": "submitted", "audio_url": None,
              "image_url": None, "lyric": None, "prompt": "test", "style": None,
              "duration": None, "created_at": None}]
        )
        songs = await client.async_generate(prompt="happy jazz")
        assert len(songs) == 1
        assert songs[0].id == "abc"
        assert songs[0].audio_url is None

    async def test_raises_on_connection_error(self, client, mock_session):
        import aiohttp
        mock_session.post.side_effect = aiohttp.ClientConnectionError("refused")
        with pytest.raises(SunoConnectionError):
            await client.async_generate(prompt="test")
