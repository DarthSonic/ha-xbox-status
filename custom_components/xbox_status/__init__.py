"""The Xbox Status integration."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import (
    CONF_DASHBOARD,
    DEFAULT_DASHBOARD,
    DOMAIN,
    SERVICE_KEYS,
    STRATEGY_FILE,
    STRATEGY_URL,
    SUPPORT_FILE,
)
from .coordinator import XboxStatusConfigEntry, XboxStatusCoordinator
from .event import reports_store

try:
    from .dashboard import async_show_dashboard
except ImportError:
    # It builds on inner parts of Home Assistant; without them only the sidebar entry is missing.
    async_show_dashboard = None

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.BINARY_SENSOR, Platform.EVENT, Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the dashboard to the frontend."""
    await _async_register_frontend(hass)
    return True


async def _async_register_frontend(hass: HomeAssistant) -> None:
    """Offer the dashboard as 'Xbox Status' in the new-dashboard dialog, and its cards."""
    if getattr(hass, "http", None) is None or "frontend" not in hass.config.components:
        return
    integration = await async_get_integration(hass, DOMAIN)
    folder = Path(__file__).parent / "frontend"
    # Only these files are served, not their folder.
    for name in (STRATEGY_FILE, SUPPORT_FILE):
        path = folder / name
        # The content hash in the URL makes browsers and the Companion app load a changed file
        # at once, also when the version stays the same (a manual copy, a beta).
        digest = await hass.async_add_executor_job(_file_digest, path)
        url = f"{STRATEGY_URL}/{name}"
        await hass.http.async_register_static_paths(
            [StaticPathConfig(url, str(path), cache_headers=False)]
        )
        add_extra_js_url(hass, f"{url}?v={integration.version}-{digest}")


def _file_digest(path: Path) -> str:
    """A short hash of a file's content."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


async def async_setup_entry(hass: HomeAssistant, entry: XboxStatusConfigEntry) -> bool:
    """Set up Xbox Status from a config entry."""
    coordinator = XboxStatusCoordinator(hass, entry)
    # Raises ConfigEntryNotReady when the first update fails.
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    _async_remove_deselected(hass, entry, coordinator.selected)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _async_add_dashboard(hass, entry)
    return True


def _async_add_dashboard(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Show the dashboard in the sidebar, unless it is switched off in the options."""
    if not entry.options.get(CONF_DASHBOARD, DEFAULT_DASHBOARD):
        return
    if async_show_dashboard is None:
        _LOGGER.warning("The dashboard cannot be added on its own; add it under Dashboards")
        return
    if (remove := async_show_dashboard(hass)) is not None:
        entry.async_on_unload(remove)


def _async_remove_deselected(
    hass: HomeAssistant, entry: ConfigEntry, selected: tuple[str, ...]
) -> None:
    """Remove the sensors of services that are no longer chosen."""
    registry = er.async_get(hass)
    for key in set(SERVICE_KEYS) - set(selected):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{key}")
        if entity_id is not None:
            registry.async_remove(entity_id)


async def async_unload_entry(hass: HomeAssistant, entry: XboxStatusConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Delete what the removed entry has stored."""
    await reports_store(hass, entry.entry_id).async_remove()
