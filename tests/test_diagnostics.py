"""Diagnostics: what users attach to issues."""

from __future__ import annotations

import json

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.xbox_status.diagnostics import async_get_config_entry_diagnostics

from .common import FakeXbox, setup


async def test_diagnostics(hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry) -> None:
    """The services, in full only where something is not in operation."""
    xbox.set("store", 2, 3)
    await setup(hass, entry)
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["setup"] == {"state": "loaded", "reason": None}
    assert diagnostics["last_update_success"] is True
    assert diagnostics["services"]["account"]["not_operational"] == []
    store = diagnostics["services"]["store"]
    assert store["state"] == "major_outage"
    assert store["not_operational"][0]["incidents"][0]["since"] == "2026-12-22T10:30:00+00:00"
    json.dumps(diagnostics)


async def test_diagnostics_without_setup(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry
) -> None:
    """A failed setup still gives the file, with the reason: runtime_data is missing then."""
    xbox.down = True
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["setup"]["state"] == "setup_retry"
    assert "unreachable" in diagnostics["setup"]["reason"]
    assert "services" not in diagnostics
    json.dumps(diagnostics)
