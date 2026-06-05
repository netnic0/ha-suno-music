"""Exception hierarchy for the Suno Music API client."""

from __future__ import annotations


class SunoError(Exception):
    """Base class for all Suno-related exceptions."""


class SunoConnectionError(SunoError):
    """HTTP connection to suno-api could not be established."""


class SunoApiError(SunoError):
    """suno-api returned a non-2xx status or an error payload."""
