"""The dashboard in the sidebar: there after the setup, gone with the entry."""

from __future__ import annotations

from typing import Any

import pytest
from homeassistant.components.frontend import DATA_PANELS, async_panel_exists
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components import xbox_status
from custom_components.xbox_status.const import (
    CONF_DASHBOARD,
    DASHBOARD_ICON,
    DASHBOARD_PATH,
    STRATEGY_FILE,
    STRATEGY_TYPE,
)

from .common import FakeXbox, make_entry, setup

STRATEGY = {"strategy": {"type": STRATEGY_TYPE}}


@pytest.fixture(autouse=True)
async def lovelace(hass: HomeAssistant) -> None:
    """Home Assistant's dashboards."""
    assert await async_setup_component(hass, "lovelace", {})


async def ask(client: Any, command: str, **data: Any) -> dict[str, Any]:
    """Send a command; returns the whole answer."""
    await client.send_json_auto_id({"type": command, **data})
    return await client.receive_json()


async def test_there_after_the_setup(
    hass: HomeAssistant,
    xbox: FakeXbox,
    entry: MockConfigEntry,
    hass_ws_client: WebSocketGenerator,
) -> None:
    """In the sidebar, in the list of dashboards, and with the strategy as its content."""
    client = await hass_ws_client(hass)
    assert not async_panel_exists(hass, DASHBOARD_PATH)
    await setup(hass, entry)
    panel = hass.data[DATA_PANELS][DASHBOARD_PATH]
    assert panel.component_name == "lovelace"
    assert panel.sidebar_title == "Xbox Status"
    assert panel.sidebar_icon == "mdi:lan-check"
    assert panel.require_admin is False
    listed = (await ask(client, "lovelace/dashboards/list"))["result"]
    assert [d["mode"] for d in listed if d["url_path"] == DASHBOARD_PATH] == ["yaml"]
    config = await ask(client, "lovelace/config", url_path=DASHBOARD_PATH)
    assert config["result"] == STRATEGY
    refused = await ask(client, "lovelace/config/save", url_path=DASHBOARD_PATH, config={})
    assert refused["success"] is False

    await hass.config_entries.async_reload(entry.entry_id)
    assert async_panel_exists(hass, DASHBOARD_PATH)
    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert not async_panel_exists(hass, DASHBOARD_PATH)
    listed = (await ask(client, "lovelace/dashboards/list"))["result"]
    assert not [d for d in listed if d["url_path"] == DASHBOARD_PATH]


async def test_switched_off(hass: HomeAssistant, xbox: FakeXbox) -> None:
    """The option hides it, also at once when it is changed."""
    entry = await setup(hass, make_entry(**{CONF_DASHBOARD: False}))
    assert not async_panel_exists(hass, DASHBOARD_PATH)
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_DASHBOARD: True})
    await hass.config_entries.async_reload(entry.entry_id)
    assert async_panel_exists(hass, DASHBOARD_PATH)


async def test_entry_from_before_the_option(hass: HomeAssistant, xbox: FakeXbox) -> None:
    """An entry without the option gets the dashboard, too."""
    entry = make_entry()
    options = {k: v for k, v in entry.options.items() if k != CONF_DASHBOARD}
    entry = MockConfigEntry(domain=entry.domain, data=dict(entry.data), options=options)
    await setup(hass, entry)
    assert async_panel_exists(hass, DASHBOARD_PATH)


async def test_own_dashboard_stays(
    hass: HomeAssistant,
    xbox: FakeXbox,
    entry: MockConfigEntry,
    hass_ws_client: WebSocketGenerator,
) -> None:
    """A dashboard the user added at this address is neither replaced nor removed."""
    client = await hass_ws_client(hass)
    made = await ask(
        client, "lovelace/dashboards/create", url_path=DASHBOARD_PATH, title="Mine", mode="storage"
    )
    assert made["success"]
    own = {"strategy": {"type": STRATEGY_TYPE, "sponsor": False}}
    await ask(client, "lovelace/config/save", url_path=DASHBOARD_PATH, config=own)
    await setup(hass, entry)
    assert (await ask(client, "lovelace/config", url_path=DASHBOARD_PATH))["result"] == own
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.data[DATA_PANELS][DASHBOARD_PATH].sidebar_title == "Mine"


async def test_without_the_inner_parts(
    hass: HomeAssistant,
    xbox: FakeXbox,
    entry: MockConfigEntry,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Should Home Assistant move them, the integration works without the sidebar entry."""
    monkeypatch.setattr(xbox_status, "async_show_dashboard", None)
    await setup(hass, entry)
    assert entry.runtime_data.data.services
    assert "add it under Dashboards" in caplog.text


def test_strategy_type_is_the_one_of_the_file() -> None:
    """The dashboard names the strategy that the file registers."""
    file = xbox_status.Path(xbox_status.__file__).parent / "frontend" / STRATEGY_FILE
    name = STRATEGY_TYPE.removeprefix("custom:")
    text = file.read_text("utf-8")
    assert f'"ll-strategy-dashboard-{name}"' in text
    # The dialog for a new dashboard suggests the icon the sidebar has.
    assert f'title: texts(hass).title, icon: "{DASHBOARD_ICON}"' in text
