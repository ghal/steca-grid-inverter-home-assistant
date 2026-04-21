"""Sensor platform for the Steca Grid Inverter integration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfFrequency,
    UnitOfPower,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator

from . import StecaGridConfigEntry
from .const import DOMAIN


@dataclass(frozen=True, kw_only=True)
class StecaGridSensorEntityDescription(SensorEntityDescription):
    """Describes a Steca Grid sensor entity."""

    measurement_key: str


MEASUREMENT_SENSORS: tuple[StecaGridSensorEntityDescription, ...] = (
    StecaGridSensorEntityDescription(
        key="ac_power",
        translation_key="ac_power",
        measurement_key="AC_Power",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
    ),
    StecaGridSensorEntityDescription(
        key="ac_voltage",
        translation_key="ac_voltage",
        measurement_key="AC_Voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    ),
    StecaGridSensorEntityDescription(
        key="ac_current",
        translation_key="ac_current",
        measurement_key="AC_Current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
    ),
    StecaGridSensorEntityDescription(
        key="ac_frequency",
        translation_key="ac_frequency",
        measurement_key="AC_Frequency",
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
    ),
    StecaGridSensorEntityDescription(
        key="dc_voltage_1",
        translation_key="dc_voltage_1",
        measurement_key="DC_Voltage1",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    ),
    StecaGridSensorEntityDescription(
        key="dc_voltage_2",
        translation_key="dc_voltage_2",
        measurement_key="DC_Voltage2",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    ),
    StecaGridSensorEntityDescription(
        key="dc_current_1",
        translation_key="dc_current_1",
        measurement_key="DC_Current1",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
    ),
    StecaGridSensorEntityDescription(
        key="dc_current_2",
        translation_key="dc_current_2",
        measurement_key="DC_Current2",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
    ),
    StecaGridSensorEntityDescription(
        key="link_voltage",
        translation_key="link_voltage",
        measurement_key="LINK_Voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    ),
    StecaGridSensorEntityDescription(
        key="derating",
        translation_key="derating",
        measurement_key="Derating",
        native_unit_of_measurement="%",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
    ),
    StecaGridSensorEntityDescription(
        key="grid_power",
        translation_key="grid_power",
        measurement_key="GridPower",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    StecaGridSensorEntityDescription(
        key="grid_consumed_power",
        translation_key="grid_consumed_power",
        measurement_key="GridConsumedPower",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    StecaGridSensorEntityDescription(
        key="grid_injected_power",
        translation_key="grid_injected_power",
        measurement_key="GridInjectedPower",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    StecaGridSensorEntityDescription(
        key="own_consumed_power",
        translation_key="own_consumed_power",
        measurement_key="OwnConsumedPower",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StecaGridConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Steca Grid sensor entities."""
    data = entry.runtime_data
    device_data = data.device_info.data
    device_info_dict = device_data["device_info"]
    serial = device_info_dict["serial"]

    device_info = DeviceInfo(
        identifiers={(DOMAIN, serial)},
        manufacturer="Steca",
        model=device_info_dict["name"],
        serial_number=serial,
        sw_version=device_data.get("sw_version"),
        configuration_url=f"http://{device_info_dict['ip_address']}",
    )

    entities: list[SensorEntity] = []

    # Measurement sensors (fast polling)
    for description in MEASUREMENT_SENSORS:
        entities.append(
            StecaGridMeasurementSensor(
                coordinator=data.measurements,
                description=description,
                device_info=device_info,
                serial=serial,
            )
        )

    # Total yield sensor (slow polling)
    entities.append(
        StecaGridTotalYieldSensor(
            coordinator=data.device_info,
            device_info=device_info,
            serial=serial,
        )
    )

    # State sensor (slow polling)
    entities.append(
        StecaGridStateSensor(
            coordinator=data.device_info,
            device_info=device_info,
            serial=serial,
        )
    )

    async_add_entities(entities)


class StecaGridMeasurementSensor(
    CoordinatorEntity[DataUpdateCoordinator[dict[str, Any]]], SensorEntity
):
    """A sensor reading a value from /measurements.xml."""

    entity_description: StecaGridSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: DataUpdateCoordinator[dict[str, Any]],
        description: StecaGridSensorEntityDescription,
        device_info: DeviceInfo,
        serial: str,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_device_info = device_info
        self._attr_unique_id = f"{serial}_{description.key}"

    @property
    def native_value(self) -> float | None:
        """Return the sensor value."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(self.entity_description.measurement_key)


class StecaGridTotalYieldSensor(
    CoordinatorEntity[DataUpdateCoordinator[dict[str, Any]]], SensorEntity
):
    """Total energy yield sensor from /all.xml."""

    _attr_has_entity_name = True
    _attr_translation_key = "total_yield"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_suggested_display_precision = 1

    def __init__(
        self,
        coordinator: DataUpdateCoordinator[dict[str, Any]],
        device_info: DeviceInfo,
        serial: str,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_device_info = device_info
        self._attr_unique_id = f"{serial}_total_yield"

    @property
    def native_value(self) -> float | None:
        """Return total yield in kWh."""
        if self.coordinator.data is None:
            return None
        total_wh = self.coordinator.data.get("total_yield_wh")
        if total_wh is None:
            return None
        return total_wh / 1000.0


class StecaGridStateSensor(
    CoordinatorEntity[DataUpdateCoordinator[dict[str, Any]]], SensorEntity
):
    """Inverter state sensor from /all.xml."""

    _attr_has_entity_name = True
    _attr_translation_key = "state"

    def __init__(
        self,
        coordinator: DataUpdateCoordinator[dict[str, Any]],
        device_info: DeviceInfo,
        serial: str,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_device_info = device_info
        self._attr_unique_id = f"{serial}_state"

    @property
    def native_value(self) -> str | None:
        """Return the inverter state."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get("state")
