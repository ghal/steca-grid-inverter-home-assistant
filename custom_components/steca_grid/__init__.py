"""The Steca Grid Inverter integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_SCAN_INTERVAL, Platform
from homeassistant.core import HomeAssistant

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN
from .coordinator import StecaGridDeviceInfoCoordinator, StecaGridMeasurementsCoordinator

PLATFORMS = [Platform.SENSOR]

type StecaGridConfigEntry = ConfigEntry[StecaGridData]


@dataclass
class StecaGridData:
    """Runtime data for a Steca Grid config entry."""

    measurements: StecaGridMeasurementsCoordinator
    device_info: StecaGridDeviceInfoCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: StecaGridConfigEntry) -> bool:
    """Set up Steca Grid Inverter from a config entry."""
    host = entry.data[CONF_HOST]
    scan_interval = entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)

    measurements_coordinator = StecaGridMeasurementsCoordinator(
        hass, host, scan_interval
    )
    device_info_coordinator = StecaGridDeviceInfoCoordinator(hass, host)

    await measurements_coordinator.async_config_entry_first_refresh()
    await device_info_coordinator.async_config_entry_first_refresh()

    entry.runtime_data = StecaGridData(
        measurements=measurements_coordinator,
        device_info=device_info_coordinator,
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: StecaGridConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
