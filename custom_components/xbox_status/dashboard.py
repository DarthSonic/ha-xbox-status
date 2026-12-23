"""The dashboard that appears in the sidebar as soon as the integration is set up.

Home Assistant has no public way for an integration to bring a dashboard. This adds one to the
list it keeps in memory, next to those from YAML: it is read-only, nothing is stored, and it is
gone when the entry is. A dashboard of the user at the same address stays and is used instead.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.components.frontend import (
    async_panel_exists,
    async_register_built_in_panel,
    async_remove_panel,
)
from homeassistant.components.lovelace.const import LOVELACE_DATA, MODE_YAML
from homeassistant.components.lovelace.dashboard import LovelaceConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.json import json_bytes, json_fragment

from .const import DASHBOARD_ICON, DASHBOARD_PATH, DASHBOARD_TITLE, STRATEGY_TYPE

_CONFIG = {"strategy": {"type": STRATEGY_TYPE}}


class XboxStatusDashboard(LovelaceConfig):
    """A dashboard that consists of the strategy; it cannot be edited."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Describe it as the list of dashboards shows it."""
        super().__init__(
            hass,
            DASHBOARD_PATH,
            {
                "id": DASHBOARD_PATH,
                "title": DASHBOARD_TITLE,
                "icon": DASHBOARD_ICON,
                "mode": MODE_YAML,
                "show_in_sidebar": True,
                "require_admin": False,
            },
        )

    @property
    def mode(self) -> str:
        """Like a dashboard from YAML: shown, but not changed in the editor."""
        return MODE_YAML

    async def async_get_info(self) -> dict[str, Any]:
        """What the system information counts."""
        return {"mode": self.mode, "views": 0}

    async def async_load(self, force: bool) -> dict[str, Any]:
        """The configuration."""
        return _CONFIG

    async def async_json(self, force: bool) -> json_fragment:
        """The configuration as the frontend gets it."""
        return json_fragment(json_bytes(_CONFIG))


@callback
def async_show_dashboard(hass: HomeAssistant) -> Callable[[], None] | None:
    """Put the dashboard into the sidebar; returns what takes it out again.

    None when there is no frontend, or when the address is taken.
    """
    lovelace = hass.data.get(LOVELACE_DATA)
    if (
        lovelace is None
        or DASHBOARD_PATH in lovelace.dashboards
        or async_panel_exists(hass, DASHBOARD_PATH)
    ):
        return None
    dashboard = XboxStatusDashboard(hass)
    async_register_built_in_panel(
        hass,
        "lovelace",
        sidebar_title=DASHBOARD_TITLE,
        sidebar_icon=DASHBOARD_ICON,
        frontend_url_path=DASHBOARD_PATH,
        config={"mode": MODE_YAML},
    )
    lovelace.dashboards[DASHBOARD_PATH] = dashboard

    @callback
    def remove() -> None:
        if lovelace.dashboards.get(DASHBOARD_PATH) is dashboard:
            del lovelace.dashboards[DASHBOARD_PATH]
            async_remove_panel(hass, DASHBOARD_PATH, warn_if_unknown=False)

    return remove
