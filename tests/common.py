"""Fixtures and helpers of this project's tests (loaded as a plugin by tests/conftest.py)."""

from __future__ import annotations

import copy
import json
from collections.abc import Generator
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.xbox_status.api import XboxStatusClient, XboxStatusError
from custom_components.xbox_status.const import (
    CONF_DASHBOARD,
    CONF_SERVICES,
    DOMAIN,
    SCAN_INTERVAL,
    SERVICE_KEYS,
    SERVICES,
)

FIXTURES = Path(__file__).parent / "fixtures"
# A real answer from a day without an outage, made by scripts/capture_fixtures.py.
STATUS: dict[str, Any] = json.loads((FIXTURES / "status_de.json").read_text("utf-8"))
IDS = {key: number for number, key in SERVICES.items()}
NAMES = {1: "None", 2: "Impacted", 3: "ScheduledMaintenance"}
START = "2026-12-22 11:00:00+00:00"


def incident(level: int | None = None, status: int = 2, **more: Any) -> dict[str, Any]:
    """An incident. Its form is the one of a real outage of 2026-12-22, which had no
    LevelOfImpact; that field is known from the code of Microsoft's page only."""
    result = {
        "Id": 4667,
        "Begin": "2026-12-22T10:30:00.0000000+00:00",
        "End": None,
        "EstimatedEndTime": None,
        "Stage": {"Id": 4, "Message": "We're close to resolving the issue"},
        "ImpactedDevices": [1, 13],
        "Status": {"Name": NAMES[status], "Id": status},
        **more,
    }
    if level is not None:
        result["LevelOfImpact"] = {"Id": level, "Name": "Some"}
    return result


class FakeXbox:
    """Microsoft's service: a real answer that tests change."""

    def __init__(self) -> None:
        """Start with everything in operation."""
        self.data = copy.deepcopy(STATUS)
        self.down = False
        self.calls = 0

    def service(self, key: str) -> dict[str, Any]:
        """The category of a service in the answer."""
        rows = [*self.data["CoreServices"], *self.data["Titles"]]
        return next(row for row in rows if row["Id"] == IDS[key])

    def set(self, key: str, status: int = 2, level: int | None = None, count: int = 1) -> None:
        """Give the first features of a service a status, with an incident if it is not fine."""
        row = self.service(key)
        row["Status"] = {"Name": NAMES[status], "Id": status}
        for index, feature in enumerate(row["Scenarios"]):
            hit = status != 1 and index < count
            feature["Status"] = {"Name": NAMES[status if hit else 1], "Id": status if hit else 1}
            feature["Incidents"] = [incident(level, status)] if hit else []

    async def answer(self, _client: XboxStatusClient, _url: str) -> Any:
        """Stand in for the request."""
        self.calls += 1
        if self.down:
            raise XboxStatusError("unreachable")
        return copy.deepcopy(self.data)


@pytest.fixture
def xbox() -> Generator[FakeXbox]:
    """The service, answering the client."""
    fake = FakeXbox()

    async def request(client: XboxStatusClient, url: str) -> Any:
        return await fake.answer(client, url)

    with patch.object(XboxStatusClient, "_request", request):
        yield fake


def make_entry(**options: Any) -> MockConfigEntry:
    """A config entry with the default options."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Xbox Status",
        data={},
        options={CONF_SERVICES: list(SERVICE_KEYS), CONF_DASHBOARD: True, **options},
    )


@pytest.fixture
def entry() -> MockConfigEntry:
    """A config entry with the default options."""
    return make_entry()


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> MockConfigEntry:
    """Add an entry and set it up."""
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def next_update(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Let the time of one update pass."""
    freezer.tick(SCAN_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


def entity_id(hass: HomeAssistant, entry: MockConfigEntry, domain: str, key: str) -> str:
    """The entity id behind a key, found by its unique id."""
    found = er.async_get(hass).async_get_entity_id(domain, DOMAIN, f"{entry.entry_id}_{key}")
    assert found is not None, key
    return found


def state(hass: HomeAssistant, entry: MockConfigEntry, key: str, domain: str = "sensor") -> str:
    """The state of an entity."""
    return hass.states.get(entity_id(hass, entry, domain, key)).state
