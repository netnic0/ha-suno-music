"""Async HTTP client wrapping the suno-api endpoints."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import aiohttp

from .exceptions import SunoApiError, SunoConnectionError
from .models import QuotaInfo, SongInfo

_LOGGER = logging.getLogger(__name__)

_POLL_INTERVAL_S = 5
_POLL_TIMEOUT_S = 120


def _parse_song(raw: dict[str, Any]) -> SongInfo:
    return SongInfo(
        id=raw["id"],
        title=raw.get("title") or "",
        status=raw.get("status") or "unknown",
        audio_url=raw.get("audio_url"),
        image_url=raw.get("image_url"),
        lyric=raw.get("lyric"),
        prompt=raw.get("prompt"),
        style=raw.get("style"),
        duration=raw.get("duration"),
        created_at=raw.get("created_at"),
    )


class SunoApiClient:
    """Thin async wrapper around the self-hosted suno-api HTTP server."""

    def __init__(self, base_url: str, session: aiohttp.ClientSession) -> None:
        self._base = base_url.rstrip("/")
        self._session = session

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{self._base}{path}"
        try:
            async with self._session.get(
                url, params=params, timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                if resp.status >= 400:
                    text = await resp.text()
                    raise SunoApiError(f"GET {path} returned {resp.status}: {text[:200]}")
                return await resp.json()
        except aiohttp.ClientError as err:
            raise SunoConnectionError(f"Cannot reach suno-api at {self._base}: {err}") from err

    async def _post(self, path: str, payload: dict[str, Any]) -> Any:
        url = f"{self._base}{path}"
        try:
            async with self._session.post(
                url, json=payload, timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                if resp.status >= 400:
                    text = await resp.text()
                    raise SunoApiError(f"POST {path} returned {resp.status}: {text[:200]}")
                return await resp.json()
        except aiohttp.ClientError as err:
            raise SunoConnectionError(f"Cannot reach suno-api at {self._base}: {err}") from err

    async def async_get_quota(self) -> QuotaInfo:
        """Fetch account quota. Used by the coordinator and config flow validation."""
        data = await self._get("/api/get_limit")
        return QuotaInfo(
            credits_left=int(data.get("credits_left", 0)),
            period=data.get("period", ""),
            monthly_limit=int(data.get("monthly_limit", 0)),
            monthly_usage=int(data.get("monthly_usage", 0)),
        )

    async def async_generate(
        self,
        prompt: str,
        make_instrumental: bool = False,
        wait_audio: bool = False,
    ) -> list[SongInfo]:
        """Submit a simple text-to-music generation request."""
        data = await self._post(
            "/api/generate",
            {
                "prompt": prompt,
                "make_instrumental": make_instrumental,
                "wait_audio": wait_audio,
            },
        )
        return [_parse_song(s) for s in data]

    async def async_custom_generate(
        self,
        prompt: str,
        tags: str,
        title: str,
        make_instrumental: bool = False,
        wait_audio: bool = False,
    ) -> list[SongInfo]:
        """Submit a custom generation request with explicit lyrics/style/title."""
        data = await self._post(
            "/api/custom_generate",
            {
                "prompt": prompt,
                "tags": tags,
                "title": title,
                "make_instrumental": make_instrumental,
                "wait_audio": wait_audio,
            },
        )
        return [_parse_song(s) for s in data]

    async def async_generate_lyrics(self, prompt: str) -> dict[str, str]:
        """Generate lyrics from a prompt. Returns {title, text}."""
        data = await self._post("/api/generate_lyrics", {"prompt": prompt})
        return {"title": data.get("title", ""), "text": data.get("text", "")}

    async def async_get_songs(self, song_ids: list[str]) -> list[SongInfo]:
        """Fetch one or more songs by ID."""
        ids_param = ",".join(song_ids)
        data = await self._get("/api/get", params={"ids": ids_param})
        if isinstance(data, list):
            return [_parse_song(s) for s in data]
        return [_parse_song(data)]

    async def async_poll_until_ready(
        self, song_ids: list[str]
    ) -> list[SongInfo]:
        """Poll /api/get until all songs have audio_url or timeout expires.

        This is called from a background task — it must NOT block the HA event loop.
        Uses asyncio.sleep between polls (async-native, event-loop friendly).
        """
        deadline = asyncio.get_event_loop().time() + _POLL_TIMEOUT_S
        while asyncio.get_event_loop().time() < deadline:
            songs = await self.async_get_songs(song_ids)
            ready = all(s.audio_url for s in songs)
            if ready:
                return songs
            _LOGGER.debug("Songs %s not yet ready, polling in %ss", song_ids, _POLL_INTERVAL_S)
            await asyncio.sleep(_POLL_INTERVAL_S)
        # Return whatever we have — callers must check audio_url
        return await self.async_get_songs(song_ids)
