"""Service handlers for the Suno Music integration."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import HomeAssistantError

from .api import SunoError
from .const import DOMAIN, EVENT_SONG_GENERATED

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant, ServiceCall

_LOGGER = logging.getLogger(__name__)


def _get_bundle(hass: HomeAssistant, call: ServiceCall) -> dict:
    """Resolve the config entry bundle for a service call."""
    entry_id = call.data.get("config_entry_id")
    domain_data: dict = hass.data.get(DOMAIN, {})

    if entry_id:
        bundle = domain_data.get(entry_id)
        if bundle is None:
            raise HomeAssistantError(f"No Suno Music config entry found with id '{entry_id}'")
        return bundle

    # Fall back to the first registered entry
    if not domain_data:
        raise HomeAssistantError("Suno Music integration is not configured")
    return next(iter(domain_data.values()))


def _fire_and_update_player(
    hass: HomeAssistant,
    bundle: dict,
    songs: list,
) -> None:
    """Fire suno_music_generated event and update the media player for each song."""
    for song in songs:
        if not song.audio_url:
            _LOGGER.warning("Song %s has no audio_url yet — skipping event", song.id)
            continue

        hass.bus.async_fire(
            EVENT_SONG_GENERATED,
            {
                "song_id": song.id,
                "title": song.title,
                "audio_url": song.audio_url,
                "image_url": song.image_url,
                "duration": song.duration,
            },
        )

        player = bundle.get("media_player")
        if player is not None:
            player.update_last_song(
                song_id=song.id,
                title=song.title,
                audio_url=song.audio_url,
            )


async def _background_poll_and_fire(
    hass: HomeAssistant,
    bundle: dict,
    song_ids: list[str],
) -> None:
    """Background task: poll until songs are ready, then fire events."""
    client = bundle["client"]
    try:
        songs = await client.async_poll_until_ready(song_ids)
        _fire_and_update_player(hass, bundle, songs)
    except SunoError as err:
        _LOGGER.error("Failed to poll song status for %s: %s", song_ids, err)


async def handle_generate_music(call: ServiceCall) -> None:
    """Handle suno_music.generate_music service call."""
    hass = call.hass
    bundle = _get_bundle(hass, call)
    client = bundle["client"]

    prompt: str = call.data["prompt"]
    make_instrumental: bool = call.data.get("make_instrumental", False)

    try:
        songs = await client.async_generate(
            prompt=prompt, make_instrumental=make_instrumental, wait_audio=False
        )
    except SunoError as err:
        raise HomeAssistantError(f"Music generation failed: {err}") from err

    song_ids = [s.id for s in songs]
    _LOGGER.debug("Generation submitted, polling for song ids: %s", song_ids)
    hass.async_create_task(
        _background_poll_and_fire(hass, bundle, song_ids),
        name=f"suno_poll_{','.join(song_ids)}",
    )


async def handle_custom_generate(call: ServiceCall) -> None:
    """Handle suno_music.custom_generate service call."""
    hass = call.hass
    bundle = _get_bundle(hass, call)
    client = bundle["client"]

    try:
        songs = await client.async_custom_generate(
            prompt=call.data["prompt"],
            tags=call.data["tags"],
            title=call.data["title"],
            make_instrumental=call.data.get("make_instrumental", False),
            wait_audio=False,
        )
    except SunoError as err:
        raise HomeAssistantError(f"Custom generation failed: {err}") from err

    song_ids = [s.id for s in songs]
    hass.async_create_task(
        _background_poll_and_fire(hass, bundle, song_ids),
        name=f"suno_poll_{','.join(song_ids)}",
    )


async def handle_generate_lyrics(call: ServiceCall) -> None:
    """Handle suno_music.generate_lyrics service call."""
    hass = call.hass
    bundle = _get_bundle(hass, call)
    client = bundle["client"]

    try:
        result = await client.async_generate_lyrics(prompt=call.data["prompt"])
    except SunoError as err:
        raise HomeAssistantError(f"Lyrics generation failed: {err}") from err

    hass.bus.async_fire(
        "suno_music_lyrics_generated",
        {"title": result.get("title"), "text": result.get("text")},
    )


async def handle_get_song_info(call: ServiceCall) -> dict[str, Any]:
    """Handle suno_music.get_song_info service call. Returns ServiceResponse."""
    hass = call.hass
    bundle = _get_bundle(hass, call)
    client = bundle["client"]

    song_id: str = call.data["song_id"]
    try:
        songs = await client.async_get_songs([song_id])
    except SunoError as err:
        raise HomeAssistantError(f"Failed to fetch song {song_id}: {err}") from err

    if not songs:
        raise HomeAssistantError(f"Song {song_id} not found")

    song = songs[0]
    return {
        "id": song.id,
        "title": song.title,
        "status": song.status,
        "audio_url": song.audio_url,
        "image_url": song.image_url,
        "lyric": song.lyric,
        "prompt": song.prompt,
        "style": song.style,
        "duration": song.duration,
        "created_at": song.created_at,
    }


async def handle_refresh_quota(call: ServiceCall) -> None:
    """Handle suno_music.refresh_quota — forces a coordinator update."""
    hass = call.hass
    bundle = _get_bundle(hass, call)
    coordinator = bundle["coordinator"]
    await coordinator.async_request_refresh()
