"""Base entity of the Xbox Status integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import XboxStatusCoordinator


class XboxStatusEntity(CoordinatorEntity[XboxStatusCoordinator]):
    """An entity of the service, named by its translation key."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: XboxStatusCoordinator, key: str) -> None:
        """Set up the entity on the device of the config entry."""
        super().__init__(coordinator)
        entry_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=coordinator.config_entry.title,
            entry_type=DeviceEntryType.SERVICE,
            manufacturer="Microsoft",
            configuration_url="https://support.xbox.com/xbox-live-status",
        )
