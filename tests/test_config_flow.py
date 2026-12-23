"""The config flow and the options flow."""

from __future__ import annotations

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.xbox_status.const import (
    CONF_DASHBOARD,
    CONF_SERVICES,
    DOMAIN,
    SERVICE_KEYS,
)

from .common import FakeXbox, setup


async def start(hass: HomeAssistant) -> dict:
    """Open the config flow."""
    return await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})


async def test_user_creates_entry(hass: HomeAssistant, xbox: FakeXbox) -> None:
    """One click: an entry with every service and the dashboard."""
    result = await start(hass)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"] == {CONF_SERVICES: list(SERVICE_KEYS), CONF_DASHBOARD: True}


async def test_user_error_then_success(hass: HomeAssistant, xbox: FakeXbox) -> None:
    """An unreachable service shows on the form; the next try succeeds."""
    xbox.down = True
    result = await start(hass)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

    xbox.down = False
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_single_entry(hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry) -> None:
    """A second entry is refused (single_config_entry in the manifest)."""
    entry.add_to_hass(hass)
    result = await start(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_options(hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry) -> None:
    """The services are saved in the order of the page, and the entry reloads with them."""
    await setup(hass, entry)
    calls = xbox.calls
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SERVICES: [], CONF_DASHBOARD: True}
    )
    assert result["errors"] == {CONF_SERVICES: "no_service"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SERVICES: ["store", "account"], CONF_DASHBOARD: False}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {CONF_SERVICES: ["account", "store"], CONF_DASHBOARD: False}
    assert xbox.calls == calls + 1, "the reload fetches again"
    assert entry.runtime_data.selected == ("account", "store")
