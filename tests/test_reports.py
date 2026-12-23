"""The event entity: what is reported, and above all what is not."""

from __future__ import annotations

from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import EVENT_HOMEASSISTANT_FINAL_WRITE
from homeassistant.core import CoreState, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.xbox_status.const import CONF_SERVICES, DOMAIN

from .common import START, FakeXbox, entity_id, make_entry, next_update, setup


def listen(hass: HomeAssistant, entry: MockConfigEntry) -> list[dict[str, Any]]:
    """Collect the reports from now on."""
    found: list[dict[str, Any]] = []

    @callback
    def note(event: Any) -> None:
        found.append(dict(event.data["new_state"].attributes))

    async_track_state_change_event(hass, [entity_id(hass, entry, "event", "reports")], note)
    return found


def short(reports: list[dict[str, Any]]) -> list[tuple[str, list[str]]]:
    """Kind and services of each report."""
    return [(r["event_type"], [s["service"] for s in r["services"]]) for r in reports]


async def test_outage_and_back(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """One report for what goes down together, one when it works again."""
    hass.config.language = "de"
    freezer.move_to(START)
    await setup(hass, entry)
    reports = listen(hass, entry)
    xbox.set("account", 2, 1)
    xbox.set("multiplayer", 2)
    await next_update(hass, freezer)
    await next_update(hass, freezer)  # the same outage is no news
    assert short(reports) == [("outage", ["account", "multiplayer"])]
    assert reports[0]["names"] == ["Konto & Profil", "Multiplayer"]
    assert reports[0]["services"][0] == {
        "service": "account",
        "name": "Konto & Profil",
        "state": "limited",
        "features": ["Anmelden"],
        "since": "2026-12-22T10:30:00+00:00",
        "estimated_end": None,
        "message": "We're close to resolving the issue",
    }

    xbox.set("account", 1)
    await next_update(hass, freezer)
    assert short(reports)[1:] == [("restored", ["account"])]
    assert reports[1]["services"][0] == {
        "service": "account",
        "name": "Konto & Profil",
        "state": "operational",
        "features": [],
        "previous": "outage",
        "minutes": 45,
    }


async def test_worse_once(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """A second report when it becomes a major outage, but none for going back and forth."""
    await setup(hass, entry)
    reports = listen(hass, entry)
    for level in (1, 3, 1, 3, None):
        xbox.set("store", 2, level)
        await next_update(hass, freezer)
    assert [r["services"][0]["state"] for r in reports] == ["limited", "major_outage"]


async def test_maintenance(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Maintenance is a kind of its own; after an outage in it, the end counts as the outage's."""
    await setup(hass, entry)
    reports = listen(hass, entry)
    for status in (3, 1, 2, 3, 1):
        xbox.set("store", status)
        await next_update(hass, freezer)
    assert [r["event_type"] for r in reports] == [
        *("maintenance", "restored", "outage", "maintenance", "restored")
    ]
    ends = [r["services"][0]["previous"] for r in reports if r["event_type"] == "restored"]
    assert ends == ["maintenance", "outage"]


async def test_first_look_only_learns(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """An outage that is there at the setup is no news; that it is over is."""
    xbox.set("store", 2)
    await setup(hass, entry)
    event = hass.states.get(entity_id(hass, entry, "event", "reports"))
    assert event.state == "unknown"
    reports = listen(hass, entry)
    xbox.set("store", 1)
    await next_update(hass, freezer)
    assert short(reports) == [("restored", ["store"])]


async def test_no_answer_is_no_news(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Neither a failed update nor a missing service is an outage, or the end of one."""
    await setup(hass, entry)
    reports = listen(hass, entry)
    xbox.set("store", 2)
    await next_update(hass, freezer)
    xbox.down = True
    await next_update(hass, freezer)
    xbox.down = False
    rows = xbox.data["CoreServices"]
    xbox.data["CoreServices"] = []
    await next_update(hass, freezer)
    xbox.data["CoreServices"] = rows
    await next_update(hass, freezer)
    assert short(reports) == [("outage", ["store"])]


@pytest.mark.parametrize(
    ("status", "expected"),
    [(2, []), (1, [("restored", ["store"])]), (3, [("maintenance", ["store"])])],
)
async def test_restart(
    hass: HomeAssistant,
    xbox: FakeXbox,
    entry: MockConfigEntry,
    hass_storage: dict,
    status: int,
    expected: list,
) -> None:
    """After a restart only what changed meanwhile is reported, and only once all is up."""
    hass_storage[f"{DOMAIN}.{entry.entry_id}"] = {
        "version": 1,
        "minor_version": 1,
        "key": f"{DOMAIN}.{entry.entry_id}",
        "data": {
            "store": {"state": "disrupted", "outage": "disrupted", "since": None},
            "account": {"state": "operational", "outage": None, "since": None},
            "games": {"state": "nonsense"},
            "apps": 5,
        },
    }
    xbox.set("store", status)
    hass.set_state(CoreState.starting)
    await setup(hass, entry)
    reports = listen(hass, entry)
    assert hass.states.get(entity_id(hass, entry, "event", "reports")).state == "unknown"
    hass.set_state(CoreState.running)
    hass.bus.async_fire("homeassistant_started")
    await hass.async_block_till_done()
    assert short(reports) == expected


async def test_stored_for_the_next_run(
    hass: HomeAssistant,
    xbox: FakeXbox,
    entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict,
) -> None:
    """What was reported is on disk after the shutdown."""
    await setup(hass, entry)
    xbox.set("store", 2, 3)
    await next_update(hass, freezer)
    hass.bus.async_fire(EVENT_HOMEASSISTANT_FINAL_WRITE)
    await hass.async_block_till_done()
    stored = hass_storage[f"{DOMAIN}.{entry.entry_id}"]["data"]
    assert stored["store"]["outage"] == "major_outage"
    assert stored["account"]["state"] == "operational"


async def test_only_chosen_services(
    hass: HomeAssistant, xbox: FakeXbox, freezer: FrozenDateTimeFactory
) -> None:
    """A service that is not chosen is not reported."""
    entry = await setup(hass, make_entry(**{CONF_SERVICES: ["store"]}))
    reports = listen(hass, entry)
    xbox.set("account", 2)
    await next_update(hass, freezer)
    assert reports == []
