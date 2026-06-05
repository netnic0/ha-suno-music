"""Constants for the Suno Music Home Assistant integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final[str] = "suno_music"

CONF_BASE_URL: Final[str] = "base_url"

DEFAULT_SCAN_INTERVAL: Final[timedelta] = timedelta(hours=24)

PLATFORMS: Final[list[str]] = ["sensor", "media_player"]

EVENT_SONG_GENERATED: Final[str] = "suno_music_generated"
