"""Sensor platform for the Suno Music integration.

Entities:
  * credits_left   — credits remaining this period
  * monthly_limit  — total credits per period
  * credits_used   — credits consumed this period
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription, SensorStateClass

from .const import DOMAIN
from .entity import SunoEntity

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import SunoCoordinator

QUOTA_SENSORS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="credits_left",
        translation_key="credits_left",
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement="credits",
    ),
    SensorEntityDescription(
        key="monthly_limit",
        translation_key="monthly_limit",
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement="credits",
    ),
    SensorEntityDescription(
        key="credits_used",
        translation_key="credits_used",
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement="credits",
    ),
)


class SunoQuotaSensor(SunoEntity, SensorEntity):
    """A quota sensor backed by the coordinator's QuotaInfo data."""

    entity_description: SensorEntityDescription

    def __init__(
        self, coordinator: SunoCoordinator, description: SensorEntityDescription
    ) -> None:
        super().__init__(coordinator, translation_key=description.translation_key or description.key)
        self.entity_description = description

    @property
    def native_value(self) -> int | None:
        if self.coordinator.data is None:
            return None
        return getattr(self.coordinator.data, self.entity_description.key, None)

    @property
    def extra_state_attributes(self) -> dict:
        if self.coordinator.data is None:
            return {}
        return {
            "period": self.coordinator.data.period,
            "last_refreshed": self.coordinator.data.fetched_at.isoformat(),
        }


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Register quota sensor entities."""
    coordinator: SunoCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    async_add_entities(SunoQuotaSensor(coordinator, desc) for desc in QUOTA_SENSORS)
