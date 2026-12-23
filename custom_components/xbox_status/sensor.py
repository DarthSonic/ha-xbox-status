"""Sensors of the Xbox Status integration: the overall status and one per service."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import Service, worst
from .const import OVERALL_KEY, STATES
from .coordinator import XboxStatusConfigEntry, XboxStatusCoordinator
from .entity import XboxStatusEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: XboxStatusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors of a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            XboxOverallSensor(coordinator, OVERALL_KEY),
            *(XboxServiceSensor(coordinator, key) for key in coordinator.selected),
        ]
    )


class XboxOverallSensor(XboxStatusEntity, SensorEntity):
    """The worst status of the chosen services."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATES

    @property
    def native_value(self) -> str | None:
        """The status from the last update."""
        return worst([service.state for service in self.coordinator.services])

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The names of the services that do not work as they should."""
        coordinator = self.coordinator
        return {
            "affected_services": [
                coordinator.service_name(s.key) for s in coordinator.services if s.is_affected
            ]
        }


class XboxServiceSensor(XboxStatusEntity, SensorEntity):
    """The status of one service."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATES
    # For the dashboard. What was affected stays in the history.
    _unrecorded_attributes = frozenset({"features", "incidents"})

    def __init__(self, coordinator: XboxStatusCoordinator, key: str) -> None:
        """Set up the sensor of a service."""
        super().__init__(coordinator, key)
        self._key = key

    @property
    def _service(self) -> Service | None:
        return self.coordinator.data.services.get(self._key)

    @property
    def native_value(self) -> str | None:
        """The status from the last update; unknown when Microsoft gives none."""
        return self._service.state if self._service else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The features of the service, and what Microsoft reports about the affected ones."""
        service = self._service
        if service is None:
            return {}
        return {
            "affected_features": [feature.name for feature in service.affected],
            "incidents": [
                {
                    "feature": feature.name,
                    "state": incident.state,
                    "since": incident.since,
                    "estimated_end": incident.estimated_end,
                    "message": incident.message,
                    "devices": list(incident.devices),
                }
                for feature in service.affected
                for incident in feature.incidents
            ],
            "features": [feature.name for feature in service.features],
        }
