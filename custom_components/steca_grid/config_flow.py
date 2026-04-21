"""Config flow for Steca Grid Inverter."""

from __future__ import annotations

import xml.etree.ElementTree as ET

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_SCAN_INTERVAL
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN, ENDPOINT_MEASUREMENTS, LOGGER

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): vol.All(
            int, vol.Range(min=10, max=300)
        ),
    }
)


class StecaGridConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Steca Grid Inverter."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].rstrip("/")
            try:
                serial, name = await self._async_validate(host)
            except (aiohttp.ClientError, TimeoutError):
                errors["base"] = "cannot_connect"
            except Exception:
                LOGGER.exception("Unexpected exception during config flow")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(serial)
                self._abort_if_unique_id_configured()
                user_input[CONF_HOST] = host
                return self.async_create_entry(title=name, data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )

    async def _async_validate(self, host: str) -> tuple[str, str]:
        """Validate the host and return (serial, name)."""
        session = async_get_clientsession(self.hass)
        url = f"http://{host}{ENDPOINT_MEASUREMENTS}"
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            resp.raise_for_status()
            text = await resp.text()

        root = ET.fromstring(text)
        device = root.find("Device")
        if device is None:
            raise ValueError("No Device element found")

        serial = device.get("Serial", "")
        name = device.get("Name", "Steca Grid Inverter")

        if not serial:
            raise ValueError("No serial number found")

        return serial, name
