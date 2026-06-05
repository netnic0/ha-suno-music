"""Media player platform for the Suno Music integration.

Exposes a virtual media player that:
  - Acts as a `play_media` target for HA automations (cast URL to real speakers)
  - Stores the last generated song as state attributes for Lovelace display
  - Does NOT implement play/pause/stop/volume — those belong to the real cast device

Supported feature: PLAY_MEDIA only. This makes the entity appear in the
media_player.play_media service entity picker without implying playback control.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from homeassistant.components.media_player import (
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
    MediaType,
)

from .const import DOMAIN
from .entity import SunoEntity

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import SunoCoordinator

_LOGGER = logging.getLogger(__name__)


class SunoMediaPlayer(SunoEntity, MediaPlayerEntity):
    """Virtual media player — bridges generated song URLs to real cast targets."""

    _attr_supported_features = MediaPlayerEntityFeature.PLAY_MEDIA
    _attr_media_content_type = MediaType.MUSIC

    def __init__(self, coordinator: SunoCoordinator) -> None:
        super().__init__(coordinator, translation_key="suno_player")
        self._attr_state = MediaPlayerState.IDLE
        self._last_song_id: str | None = None
        self._last_song_title: str | None = None
        self._last_audio_url: str | None = None

    @property
    def state(self) -> MediaPlayerState:
        return self._attr_state

    @property
    def media_title(self) -> str | None:
        return self._last_song_title

    @property
    def media_content_id(self) -> str | None:
        return self._last_audio_url

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "last_song_id": self._last_song_id,
            "last_song_title": self._last_song_title,
            "last_audio_url": self._last_audio_url,
        }

    async def async_play_media(
        self, media_type: MediaType | str, media_id: str, **kwargs: Any
    ) -> None:
        """Store the media URL — automations use this entity as a data source."""
        self._last_audio_url = media_id
        self._attr_state = MediaPlayerState.PLAYING
        self.async_write_ha_state()

    def update_last_song(self, song_id: str, title: str, audio_url: str) -> None:
        """Called by service handlers when a new song is ready."""
        self._last_song_id = song_id
        self._last_song_title = title
        self._last_audio_url = audio_url
        self._attr_state = MediaPlayerState.IDLE
        self.async_write_ha_state()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Register the Suno media player entity."""
    coordinator: SunoCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    player = SunoMediaPlayer(coordinator)
    hass.data[DOMAIN][entry.entry_id]["media_player"] = player
    async_add_entities([player])
