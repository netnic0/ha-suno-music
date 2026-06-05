"""Pytest fixtures for the Suno Music integration test suite.

Two layers:
1. Pure-library helpers (no HA runtime) — used by test_client.py
2. HA-native helpers — used by test_config_flow.py and test_init.py
   Requires pytest-homeassistant-custom-component (PHCC).
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.suno_music.api.models import QuotaInfo, SongInfo

if TYPE_CHECKING:
    from pytest_homeassistant_custom_component.common import MockConfigEntry


# --- Pure-library helpers -------------------------------------------------------

FAKE_BASE_URL = "http://localhost:3000"


@pytest.fixture
def mock_quota() -> QuotaInfo:
    return QuotaInfo(
        credits_left=50,
        period="monthly",
        monthly_limit=100,
        monthly_usage=50,
        fetched_at=datetime(2026, 6, 5, 10, 0, 0, tzinfo=UTC),
    )


@pytest.fixture
def mock_song() -> SongInfo:
    return SongInfo(
        id="abc-123",
        title="Test Song",
        status="complete",
        audio_url="https://cdn.suno.ai/abc-123.mp3",
        image_url="https://cdn.suno.ai/abc-123.jpg",
        lyric="La la la",
        prompt="happy jazz",
        style="jazz",
        duration=120.0,
        created_at="2026-06-05T10:00:00Z",
    )


@pytest.fixture
def mock_song_pending() -> SongInfo:
    """A song that hasn't finished generating yet — no audio_url."""
    return SongInfo(
        id="def-456",
        title="",
        status="submitted",
        audio_url=None,
        image_url=None,
        lyric=None,
        prompt="sad ballad",
        style=None,
        duration=None,
        created_at=None,
    )


# --- HA-native fixtures ---------------------------------------------------------


@pytest.fixture
def mock_config_entry_data() -> dict:
    return {"base_url": FAKE_BASE_URL}


@pytest.fixture
def mock_config_entry(mock_config_entry_data: dict) -> "MockConfigEntry":
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.suno_music.const import DOMAIN

    return MockConfigEntry(
        domain=DOMAIN,
        title=f"Suno Music ({FAKE_BASE_URL})",
        data=mock_config_entry_data,
        unique_id=FAKE_BASE_URL,
        version=1,
        minor_version=1,
    )
