"""Setting up and unloading an entry, the sensors, and what happens when the service fails."""

from __future__ import annotations

import json

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.xbox_status.const import CONF_SERVICES, DOMAIN, SERVICE_KEYS

from .common import FakeXbox, entity_id, make_entry, next_update, setup, state


async def test_setup_and_unload(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry
) -> None:
    """A sensor per service, the overall status and the outage sensor."""
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    for key in ("overall", *SERVICE_KEYS):
        assert state(hass, entry, key) == "operational"
    assert state(hass, entry, "problem", "binary_sensor") == "off"
    attributes = hass.states.get(entity_id(hass, entry, "sensor", "account")).attributes
    assert attributes["features"][0] == "Anmelden"
    assert attributes["affected_features"] == attributes["incidents"] == []
    assert len(json.dumps(dict(attributes))) < 16000

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_outage(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """An outage shows at its service, in the overall status and in the outage sensor."""
    hass.config.language = "de"
    await setup(hass, entry)
    xbox.set("account", 2, 3, count=2)
    xbox.set("store", 3)
    await next_update(hass, freezer)
    assert state(hass, entry, "account") == "major_outage"
    assert state(hass, entry, "store") == "maintenance"
    assert state(hass, entry, "overall") == "major_outage"
    assert state(hass, entry, "problem", "binary_sensor") == "on"
    overall = hass.states.get(entity_id(hass, entry, "sensor", "overall"))
    assert overall.attributes["affected_services"] == ["Konto & Profil", "Store & Abos"]
    account = hass.states.get(entity_id(hass, entry, "sensor", "account"))
    assert account.attributes["affected_features"] == ["Anmelden", "Anmelden bei mehreren Geräten"]
    assert account.attributes["incidents"][0] == {
        "feature": "Anmelden",
        "state": "major_outage",
        "since": "2026-12-22T10:30:00+00:00",
        "estimated_end": None,
        "message": "We're close to resolving the issue",
        "devices": ["XBOX One", "XBOX Series X"],
    }

    xbox.set("account", 1)
    await next_update(hass, freezer)
    assert state(hass, entry, "overall") == "maintenance"
    assert state(hass, entry, "problem", "binary_sensor") == "off"


async def test_only_chosen_services(hass: HomeAssistant, xbox: FakeXbox) -> None:
    """Other services have no sensor and do not count; the sensor of one left out goes."""
    entry = make_entry()
    xbox.set("games", 2, 3)
    await setup(hass, entry)
    assert state(hass, entry, "overall") == "major_outage"
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, CONF_SERVICES: ["store", "account"]}
    )
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert state(hass, entry, "overall") == "operational"
    assert state(hass, entry, "problem", "binary_sensor") == "off"
    found = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    keys = {e.unique_id.removeprefix(f"{entry.entry_id}_") for e in found if e.domain == "sensor"}
    assert keys == {"overall", "store", "account"}


async def test_service_without_status(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry
) -> None:
    """A service that is missing in the answer is unknown, not fine."""
    xbox.data["Titles"] = []
    await setup(hass, entry)
    assert state(hass, entry, "games") == "unknown"
    assert state(hass, entry, "account") == "operational"


async def test_unreachable_at_start_retries(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry
) -> None:
    """When the service fails at the start, Home Assistant tries again later."""
    xbox.down = True
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_failed_update(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Without an answer the status is unavailable; the next good one brings it back."""
    await setup(hass, entry)
    xbox.down = True
    await next_update(hass, freezer)
    for key in ("overall", "account"):
        assert state(hass, entry, key) == "unavailable"
    assert state(hass, entry, "problem", "binary_sensor") == "unavailable"
    xbox.down = False
    await next_update(hass, freezer)
    assert state(hass, entry, "overall") == "operational"


async def test_unknown_service_is_logged_once(
    hass: HomeAssistant,
    xbox: FakeXbox,
    entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A service Microsoft adds shows up in the log."""
    xbox.data["Titles"].append({"Id": 99, "Name": "New", "Status": {"Id": 1}, "Scenarios": []})
    await setup(hass, entry)
    await next_update(hass, freezer)
    assert caplog.text.count("does not know: 99 New") == 1


async def test_remove_deletes_the_store(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, hass_storage: dict
) -> None:
    """Nothing stays behind when the entry is removed."""
    hass_storage[f"{DOMAIN}.{entry.entry_id}"] = {"version": 1, "data": {}}
    await setup(hass, entry)
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert f"{DOMAIN}.{entry.entry_id}" not in hass_storage
