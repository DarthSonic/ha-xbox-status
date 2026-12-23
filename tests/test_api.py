"""Reading Microsoft's answer: states, incidents, and what is not as expected."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.xbox_status.api import (
    STATUS_URL,
    XboxStatusClient,
    XboxStatusError,
    locale_for,
    parse_status,
)
from custom_components.xbox_status.const import SERVICE_KEYS

from .common import STATUS, FakeXbox, incident


def test_real_answer() -> None:
    """Every service is known and in operation; Discord has its own name."""
    status = parse_status(STATUS)
    assert tuple(status.services) == SERVICE_KEYS
    assert {s.state for s in status.services.values()} == {"operational"}
    assert all(s.features for s in status.services.values())
    assert status.unknown == ()
    assert status.updated
    assert "Discord" in [f.name for f in status.services["apps"].features]


@pytest.mark.parametrize(
    ("status", "level", "state"),
    [
        (2, None, "disrupted"),
        (2, 0, "disrupted"),
        (2, 1, "limited"),
        (2, 2, "limited"),
        (2, 3, "major_outage"),
        (3, 3, "maintenance"),
        (3, None, "maintenance"),
        (1, None, "operational"),
    ],
)
def test_states(status: int, level: int | None, state: str) -> None:
    """The status decides whether there is a problem, the level how bad it is."""
    fake = FakeXbox()
    fake.set("store", status, level)
    services = parse_status(fake.data).services
    assert services["store"].state == state
    assert services["account"].state == "operational"


def test_worst_feature_counts() -> None:
    """A service is as bad as its worst feature; maintenance does not hide an outage."""
    fake = FakeXbox()
    fake.set("account", 2, 1, count=2)
    features = fake.service("account")["Scenarios"]
    features[1]["Incidents"] = [incident(1), incident(3)]
    features[2].update(Status={"Id": 3}, Incidents=[incident(None, 3)])
    service = parse_status(fake.data).services["account"]
    assert service.state == "major_outage"
    assert [f.state for f in service.affected] == ["limited", "major_outage", "maintenance"]
    assert service.main_incident.state == "major_outage"


def test_incident_details() -> None:
    """Times in one form, devices by name, the message of Microsoft."""
    fake = FakeXbox()
    fake.set("account", 2)
    row = fake.service("account")["Scenarios"][0]
    row["Incidents"][0]["EstimatedEndTime"] = "2026-12-22T14:00:00+02:00"
    found = parse_status(fake.data).services["account"].features[0].incidents[0]
    assert found.since == "2026-12-22T10:30:00+00:00"
    assert found.estimated_end == "2026-12-22T12:00:00+00:00"
    assert found.message == "We're close to resolving the issue"
    assert found.devices == ("XBOX One", "XBOX Series X")


def test_service_without_details() -> None:
    """A service that is impacted without saying where is still an outage."""
    fake = FakeXbox()
    fake.service("games")["Status"] = {"Id": 2}
    fake.service("apps")["Status"] = {"Id": 3}
    fake.service("support")["Status"] = {"Id": 0}
    fake.service("store").update(Status={"Id": 9}, Scenarios=None)
    services = parse_status(fake.data).services
    assert services["games"].state == "disrupted"
    assert services["apps"].state == "maintenance"
    assert services["support"].state is None
    assert services["store"].state is None


@pytest.mark.parametrize(
    "broken",
    [
        {"Status": "x", "Incidents": "x"},
        {"Status": {"Id": 2}, "Incidents": [None, 1, {}], "Devices": {}},
        {"Status": {"Id": 2}, "Incidents": [{"Begin": 5, "Stage": 1, "ImpactedDevices": 7}]},
        {"Status": {"Id": 2}, "Incidents": [{"Begin": "0001-01-01T00:00:00+14:00"}]},
        {"Name": None},
        {"Name": ["x"], "Id": "x"},
    ],
)
def test_odd_parts_are_skipped(broken: dict[str, Any]) -> None:
    """A part in another form does not break the rest."""
    fake = FakeXbox()
    fake.service("account")["Scenarios"][0].update(broken)
    services = parse_status(fake.data).services
    assert services["store"].state == "operational"
    assert services["account"].state in ("operational", "disrupted")


def test_long_text_is_cut() -> None:
    """A text without end does not go into the states."""
    fake = FakeXbox()
    fake.set("account")
    fake.service("account")["Scenarios"][0]["Name"] = "x" * 5000
    assert len(parse_status(fake.data).services["account"].features[0].name) == 500


@pytest.mark.parametrize(
    "answer",
    [None, [], "x", {}, {"CoreServices": []}, {"CoreServices": [{"Id": 23, "Status": None}]}],
)
def test_no_status_is_an_error(answer: Any) -> None:
    """An answer without a status must not look like good news."""
    with pytest.raises(XboxStatusError):
        parse_status(answer)


def test_new_service_is_named() -> None:
    """A category this version does not know is noted."""
    fake = FakeXbox()
    fake.data["Titles"].append({"Id": 99, "Name": "New", "Status": {"Id": 2}, "Scenarios": []})
    assert parse_status(fake.data).unknown == ("99 New",)


@pytest.mark.parametrize(
    ("language", "locale"),
    [
        ("de", "de-DE"),
        ("de-CH", "de-DE"),
        ("en-GB", "en-GB"),
        ("es-419", "es-MX"),
        ("pt-BR", "pt-BR"),
        ("zh-Hant", "zh-TW"),
        ("eo", "en-US"),
        (None, "en-US"),
    ],
)
def test_locale(language: str | None, locale: str) -> None:
    """Home Assistant's languages as the service knows them."""
    assert locale_for(language) == locale


async def test_client_retries(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """A busy service gets three tries; the address has market and language."""
    url = f"{STATUS_URL}/DE/de-DE"
    aioclient_mock.get(url, status=503)
    client = XboxStatusClient(async_get_clientsession(hass), "DE", "de")
    with patch("custom_components.xbox_status.api.asyncio.sleep", AsyncMock()):
        with pytest.raises(XboxStatusError, match="503"):
            await client.async_get_status()
        assert aioclient_mock.call_count == 3
        aioclient_mock.clear_requests()
        aioclient_mock.get(url, text="<html>")
        with pytest.raises(XboxStatusError):
            await client.async_get_status()
        aioclient_mock.clear_requests()
        aioclient_mock.get(url, json=STATUS)
        assert (await client.async_get_status()).services["store"].state == "operational"
