"""Diagnostics: what users attach to issues."""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.xbox_status.api import STATUS_URL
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


@pytest.mark.parametrize("answer", [{"status": 404}, {"status": 503}, {"exc": "timeout"}])
async def test_reason_without_country(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    entry: MockConfigEntry,
    answer: dict[str, Any],
) -> None:
    """The reason of a failed setup does not tell the country and language of the user."""
    hass.config.country = "DE"
    hass.config.language = "de"
    url = f"{STATUS_URL}/DE/de-DE"
    if "exc" in answer:
        # As aiohttp words it.
        answer = {"exc": TimeoutError(f"Connection timeout to host {url}")}
    aioclient_mock.get(url, **answer)
    with patch("custom_components.xbox_status.api.asyncio.sleep", AsyncMock()):
        await setup(hass, entry)
    assert aioclient_mock.call_count
    reason = (await async_get_config_entry_diagnostics(hass, entry))["setup"]["reason"]
    assert reason
    assert "DE" not in reason
