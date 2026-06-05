"""Immutable data models for Suno Music API responses."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass(frozen=True, slots=True)
class QuotaInfo:
    """Suno account quota snapshot from /api/get_limit."""

    credits_left: int
    period: str
    monthly_limit: int
    monthly_usage: int
    fetched_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @property
    def credits_used(self) -> int:
        return self.monthly_usage


@dataclass(frozen=True, slots=True)
class SongInfo:
    """A single song returned by the suno-api."""

    id: str
    title: str
    status: str
    audio_url: str | None
    image_url: str | None
    lyric: str | None
    prompt: str | None
    style: str | None
    duration: float | None
    created_at: str | None
