"""Base entity class for the Suno Music integration."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

if TYPE_CHECKING:
    from .coordinator import SunoCoordinator


class SunoEntity(CoordinatorEntity["SunoCoordinator"]):
    """Base entity bound to the Suno Music virtual device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SunoCoordinator, translation_key: str) -> None:
        super().__init__(coordinator)
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"suno_music_{coordinator.entry_id}_{translation_key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry_id)},
            name="Suno Music",
            manufacturer="Suno",
            model="suno-api",
        )
