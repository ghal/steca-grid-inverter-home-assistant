"""Constants for the Steca Grid Inverter integration."""

import logging

DOMAIN = "steca_grid"
LOGGER = logging.getLogger(__package__)

DEFAULT_SCAN_INTERVAL = 30
DEVICE_INFO_SCAN_INTERVAL = 300

ENDPOINT_MEASUREMENTS = "/measurements.xml"
ENDPOINT_ALL = "/all.xml"
