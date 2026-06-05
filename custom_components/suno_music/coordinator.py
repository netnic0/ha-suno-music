"""Data update coordinator for Suno Music."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import TYPE_CHECKING

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import QuotaInfo, SunoError
from .const import DEFAULT_SCAN_INTERVAL

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .api import SunoApiClient

_LOGGER = logging.getLogger(__name__)


class SunoCoordinator(DataUpdateCoordinator[QuotaInfo]):
    """Manages quota data. Refreshes every 24h as a safety net; manually on service calls."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: SunoApiClient,
        entry_id: str,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="Suno Music quota",
            update_interval=DEFAULT_SCAN_INTERVAL,
            always_update=False,
        )
        self._client = client
        self.entry_id = entry_id

    async def _async_update_data(self) -> QuotaInfo:
        try:
            return await self._client.async_get_quota()
        except SunoError as err:
            raise UpdateFailed(f"Suno quota fetch failed: {err}") from err
