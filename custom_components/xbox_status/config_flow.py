"""Config and options flow of the Xbox Status integration."""

from __future__ import annotations

from typing import Any

import probatio
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import XboxStatusClient, XboxStatusError
from .const import CONF_DASHBOARD, CONF_SERVICES, DEFAULT_DASHBOARD, DOMAIN, SERVICE_KEYS
from .coordinator import selected_services


class XboxStatusConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up Xbox Status."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Check that the service answers; one entry is enough (single_config_entry)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            config = self.hass.config
            client = XboxStatusClient(
                async_get_clientsession(self.hass), config.country, config.language
            )
            try:
                await client.async_get_status()
            except XboxStatusError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title="Xbox Status",
                    data={},
                    options={
                        CONF_SERVICES: list(SERVICE_KEYS),
                        CONF_DASHBOARD: DEFAULT_DASHBOARD,
                    },
                )
        return self.async_show_form(step_id="user", errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> XboxStatusOptionsFlow:
        """Options of an entry."""
        return XboxStatusOptionsFlow()


class XboxStatusOptionsFlow(OptionsFlowWithReload):
    """The services to watch and the dashboard; the entry reloads after a change."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show and save the options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            chosen = [key for key in SERVICE_KEYS if key in user_input[CONF_SERVICES]]
            if chosen:
                return self.async_create_entry(
                    data={
                        CONF_SERVICES: chosen,
                        CONF_DASHBOARD: user_input[CONF_DASHBOARD],
                    }
                )
            errors[CONF_SERVICES] = "no_service"
        schema = probatio.Schema(
            {
                probatio.Required(
                    CONF_SERVICES, default=list(selected_services(self.config_entry))
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=list(SERVICE_KEYS),
                        multiple=True,
                        mode=SelectSelectorMode.LIST,
                        translation_key="service",
                    )
                ),
                probatio.Required(
                    CONF_DASHBOARD,
                    default=self.config_entry.options.get(CONF_DASHBOARD, DEFAULT_DASHBOARD),
                ): BooleanSelector(),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
