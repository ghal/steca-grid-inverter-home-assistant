"""Data coordinators for the Steca Grid Inverter integration."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import timedelta
from typing import Any

import aiohttp

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DEVICE_INFO_SCAN_INTERVAL,
    ENDPOINT_ALL,
    ENDPOINT_MEASUREMENTS,
    LOGGER,
)


def parse_measurements_xml(raw: str) -> dict[str, Any]:
    """Parse /measurements.xml into a flat dict keyed by measurement Type."""
    root = ET.fromstring(raw)
    device = root.find("Device")
    if device is None:
        raise ValueError("No Device element in measurements XML")

    data: dict[str, Any] = {}
    measurements = device.find("Measurements")
    if measurements is not None:
        for m in measurements.findall("Measurement"):
            mtype = m.get("Type")
            if mtype is None:
                continue
            value_str = m.get("Value")
            if value_str is not None and value_str != "":
                try:
                    data[mtype] = float(value_str)
                except ValueError:
                    data[mtype] = None
            else:
                data[mtype] = None

    return data


def parse_all_xml(raw: str) -> dict[str, Any]:
    """Parse /all.xml into a structured dict."""
    root = ET.fromstring(raw)
    device = root.find("Device")
    if device is None:
        raise ValueError("No Device element in all.xml")

    # Device info
    device_info = {
        "name": device.get("Name", "Steca Grid Inverter"),
        "serial": device.get("Serial", ""),
        "nominal_power": device.get("NominalPower", ""),
        "ip_address": device.get("IpAddress", ""),
        "platform": device.get("Platform", ""),
        "hmi_platform": device.get("HmiPlatform", ""),
    }

    # State
    state_elem = device.find("State")
    state = state_elem.get("Value", "Unknown") if state_elem is not None else "Unknown"

    # Total yield
    total_yield_wh: float | None = None
    yields = device.find("Yields")
    if yields is not None:
        for y in yields.findall("Yield"):
            if y.get("Type") == "Produced" and y.get("Slot") == "Total":
                yv = y.find("YieldValue")
                if yv is not None:
                    val = yv.get("Value")
                    if val is not None:
                        try:
                            total_yield_wh = float(val)
                        except ValueError:
                            pass

    # Software version (HMI APP)
    sw_version = None
    versions = device.find("Versions")
    if versions is not None:
        for sw in versions.findall("Software"):
            if sw.get("Device") == "HMI" and sw.get("Name") == "APP":
                sw_version = sw.get("Version")
                break

    # Measurements (also available in all.xml)
    measurements: dict[str, Any] = {}
    meas_elem = device.find("Measurements")
    if meas_elem is not None:
        for m in meas_elem.findall("Measurement"):
            mtype = m.get("Type")
            if mtype is None:
                continue
            value_str = m.get("Value")
            if value_str is not None and value_str != "":
                try:
                    measurements[mtype] = float(value_str)
                except ValueError:
                    measurements[mtype] = None
            else:
                measurements[mtype] = None

    return {
        "device_info": device_info,
        "state": state,
        "total_yield_wh": total_yield_wh,
        "sw_version": sw_version,
        "measurements": measurements,
    }


class StecaGridMeasurementsCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator for polling /measurements.xml."""

    def __init__(self, hass: HomeAssistant, host: str, scan_interval: int) -> None:
        """Initialize."""
        super().__init__(
            hass,
            LOGGER,
            name="Steca Grid Measurements",
            update_interval=timedelta(seconds=scan_interval),
        )
        self.host = host

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch measurements from the inverter."""
        session = async_get_clientsession(self.hass)
        url = f"http://{self.host}{ENDPOINT_MEASUREMENTS}"
        try:
            async with session.get(
                url, timeout=aiohttp.ClientTimeout(total=10)
            ) as resp:
                resp.raise_for_status()
                text = await resp.text()
            return parse_measurements_xml(text)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise UpdateFailed(f"Error communicating with inverter: {err}") from err
        except ET.ParseError as err:
            raise UpdateFailed(f"Error parsing inverter response: {err}") from err


class StecaGridDeviceInfoCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator for polling /all.xml."""

    def __init__(self, hass: HomeAssistant, host: str) -> None:
        """Initialize."""
        super().__init__(
            hass,
            LOGGER,
            name="Steca Grid Device Info",
            update_interval=timedelta(seconds=DEVICE_INFO_SCAN_INTERVAL),
        )
        self.host = host

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch full device info from the inverter."""
        session = async_get_clientsession(self.hass)
        url = f"http://{self.host}{ENDPOINT_ALL}"
        try:
            async with session.get(
                url, timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                resp.raise_for_status()
                text = await resp.text()
            return parse_all_xml(text)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise UpdateFailed(f"Error communicating with inverter: {err}") from err
        except ET.ParseError as err:
            raise UpdateFailed(f"Error parsing inverter response: {err}") from err
