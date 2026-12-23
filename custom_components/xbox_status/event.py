"""The reports: an event entity that fires when a service goes down or works again."""

from __future__ import annotations

from typing import Any

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN, EVENT_TYPES, REPORTS_KEY, STORE_VERSION
from .coordinator import XboxStatusConfigEntry, XboxStatusCoordinator
from .entity import XboxStatusEntity
from .reports import Reports

PARALLEL_UPDATES = 0


def reports_store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    """Where the entity keeps what it has reported, so a restart repeats nothing."""
    return Store(hass, STORE_VERSION, f"{DOMAIN}.{entry_id}")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: XboxStatusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the reports."""
    async_add_entities([XboxStatusReports(entry.runtime_data)])


class XboxStatusReports(XboxStatusEntity, EventEntity):
    """Fires once per kind of news in an update, with the services it is about."""

    _attr_event_types = EVENT_TYPES
    _unrecorded_attributes = frozenset({"services"})

    def __init__(self, coordinator: XboxStatusCoordinator) -> None:
        """Set up the event entity."""
        super().__init__(coordinator, REPORTS_KEY)
        self._reports = Reports()
        self._store = reports_store(coordinator.hass, coordinator.config_entry.entry_id)
        self._started = False

    @property
    def available(self) -> bool:
        """The last report stays valid when the status cannot be read."""
        return True

    async def async_added_to_hass(self) -> None:
        """Compare with the last run, but only once the automations listen."""
        await super().async_added_to_hass()
        self._reports.load(await self._store.async_load(), self.coordinator.selected)
        self.async_on_remove(async_at_started(self.hass, self._start))

    async def async_will_remove_from_hass(self) -> None:
        """Save now: a later save would miss a reload, or outlive the removal of the entry."""
        if self._started:
            await self._store.async_save(self._reports.as_dict())
        await super().async_will_remove_from_hass()

    @callback
    def _start(self, _hass: HomeAssistant) -> None:
        self._started = True
        self._report()

    @callback
    def _handle_coordinator_update(self) -> None:
        if self._started and self.coordinator.last_update_success:
            self._report()

    @callback
    def _report(self) -> None:
        before = self._reports.as_dict()
        news = self._reports.update(self.coordinator.services, dt_util.utcnow())
        # In the order of the types: what broke comes before what works again.
        for event_type in EVENT_TYPES:
            if services := news.get(event_type):
                for service in services:
                    service["name"] = self.coordinator.service_name(service["service"])
                self._trigger_event(
                    event_type,
                    {"names": [service["name"] for service in services], "services": services},
                )
                self.async_write_ha_state()
        if self._reports.as_dict() != before:
            self._store.async_delay_save(self._reports.as_dict)
