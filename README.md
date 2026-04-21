# Steca Grid Inverter - Home Assistant Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

Home Assistant custom integration for **Steca Grid** solar inverters with a built-in web interface.

Tested with StecaGrid 5011, but should work with other Steca Grid models that expose the same HTTP interface (e.g., StecaGrid 3600, 4200, 8000+).

## Features

- Real-time monitoring of AC and DC electrical parameters
- Two PV string inputs (voltage and current per string)
- Total energy yield tracking (compatible with HA Energy Dashboard)
- Inverter state monitoring
- Automatic discovery of inverter model and serial number
- No external dependencies

## Sensors

| Sensor | Unit | Update Interval |
|--------|------|-----------------|
| AC Power | W | 30s |
| AC Voltage | V | 30s |
| AC Current | A | 30s |
| AC Frequency | Hz | 30s |
| DC Voltage String 1 | V | 30s |
| DC Voltage String 2 | V | 30s |
| DC Current String 1 | A | 30s |
| DC Current String 2 | A | 30s |
| Link Voltage | V | 30s |
| Derating | % | 30s |
| Total Energy Yield | kWh | 5min |
| Inverter State | - | 5min |

Additional sensors (disabled by default, enable if you have an external meter):
Grid Power, Grid Consumed Power, Grid Injected Power, Own Consumed Power.

## Installation

### HACS (Recommended)

1. Open HACS in Home Assistant
2. Click the three dots menu > **Custom repositories**
3. Add this repository URL and select **Integration** as the category
4. Click **Download**
5. Restart Home Assistant

### Manual

1. Copy `custom_components/steca_grid` to your Home Assistant `config/custom_components/` directory
2. Restart Home Assistant

## Configuration

1. Go to **Settings** > **Devices & Services** > **Add Integration**
2. Search for **Steca Grid Inverter**
3. Enter the IP address of your inverter
4. Optionally adjust the scan interval (default: 30 seconds)

## Energy Dashboard

To track solar production in the Energy Dashboard:

1. Go to **Settings** > **Dashboards** > **Energy**
2. Under **Solar Panels**, click **Add Solar Production**
3. Select the **Total Energy Yield** sensor

## Requirements

- Steca Grid inverter with built-in web interface accessible on the local network
- The inverter must be reachable via HTTP (no HTTPS)
- No authentication required
