"""Diagnostics of the Xbox Status integration."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.core import HomeAssistant

from .const import STATE_OPERATIONAL
from .coordinator import XboxStatusConfigEntry, XboxStatusCoordinator


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: XboxStatusConfigEntry
) -> dict[str, Any]:
    """The options, how the setup went, and what the last update returned.

    There is nothing secret or personal in it: the integration has no account, and the status is
    the same for everyone. The country and language of Home Assistant are left out.
    """
    diagnostics: dict[str, Any] = {
        "options": dict(entry.options),
        "setup": {"state": entry.state.value, "reason": entry.reason},
    }
    # Home Assistant sets runtime_data only once the setup succeeded, and removes it on unload.
    coordinator: XboxStatusCoordinator | None = getattr(entry, "runtime_data", None)
    if coordinator is None:
        return diagnostics
    data = coordinator.data
    diagnostics["last_update_success"] = coordinator.last_update_success
    diagnostics["updated"] = data.updated
    diagnostics["unknown_services"] = list(data.unknown)
    diagnostics["services"] = {
        key: {
            "state": service.state,
            "features": len(service.features),
            "not_operational": [
                asdict(feature)
                for feature in service.features
                if feature.state != STATE_OPERATIONAL
            ],
        }
        for key, service in data.services.items()
    }
    return diagnostics
