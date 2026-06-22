"""Sensor platform for Utah DEQ Air Quality integration."""
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import UtahDaqDataUpdateCoordinator

SENSOR_TYPES: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="pm25",
        name="PM2.5",
        native_unit_of_measurement="µg/m³",
        device_class=SensorDeviceClass.PM25,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="pm25_24hr_avg",
        name="PM2.5 24hr Average",
        native_unit_of_measurement="µg/m³",
        device_class=SensorDeviceClass.PM25,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="ozone",
        name="Ozone",
        native_unit_of_measurement="ppm",
        device_class=SensorDeviceClass.OZONE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="ozone_8hr_avg",
        name="Ozone 8hr Average",
        native_unit_of_measurement="ppm",
        device_class=SensorDeviceClass.OZONE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="nox",
        name="Nitrogen Oxides (NOx)",
        native_unit_of_measurement="ppm",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="no2",
        name="Nitrogen Dioxide (NO2)",
        native_unit_of_measurement="ppm",
        device_class=SensorDeviceClass.NITROGEN_DIOXIDE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="temperature",
        name="Temperature",
        native_unit_of_measurement="°F",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="relative_humidity",
        name="Relative Humidity",
        native_unit_of_measurement="%",
        device_class=SensorDeviceClass.HUMIDITY,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="wind_speed",
        name="Wind Speed",
        native_unit_of_measurement="mph",
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="wind_direction",
        name="Wind Direction",
        native_unit_of_measurement="°",
        device_class=SensorDeviceClass.WIND_DIRECTION,
    ),
    SensorEntityDescription(
        key="co",
        name="Carbon Monoxide (CO)",
        native_unit_of_measurement="ppm",
        device_class=SensorDeviceClass.CO,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="solar_radiation",
        name="Solar Radiation",
        native_unit_of_measurement="W/m²",
        device_class=SensorDeviceClass.IRRADIANCE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="so2",
        name="Sulfur Dioxide (SO2)",
        native_unit_of_measurement="ppb",
        device_class=SensorDeviceClass.SULPHUR_DIOXIDE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="noy",
        name="Total Reactive Nitrogen (NOy)",
        native_unit_of_measurement="ppm",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="bp",
        name="Barometric Pressure",
        native_unit_of_measurement="mmHg",
        device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="pm10",
        name="PM10",
        native_unit_of_measurement="µg/m³",
        device_class=SensorDeviceClass.PM10,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="date",
        name="Last Reading Time",
        icon="mdi:clock",
    ),
)

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Utah DEQ Air Quality sensor platform."""
    coordinator: UtahDaqDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = []
    for description in SENSOR_TYPES:
        if description.key in coordinator.data:
            entities.append(UtahDaqSensor(coordinator, description))

    async_add_entities(entities)

class UtahDaqSensor(CoordinatorEntity[UtahDaqDataUpdateCoordinator], SensorEntity):
    """Representation of a Utah DEQ Air Quality sensor."""

    entity_description: SensorEntityDescription

    def __init__(
        self,
        coordinator: UtahDaqDataUpdateCoordinator,
        description: SensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description

        # Unique ID based on site ID and sensor key
        self._attr_unique_id = f"{coordinator.site_id}_{description.key}"

        # Set name relative to the site
        self._attr_name = f"{coordinator.site_name} {description.name}"

        # Group all entities under the monitoring station device
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.site_id)},
            name=f"Utah DEQ - {coordinator.site_name}",
            manufacturer="Utah Department of Environmental Quality",
            model="DAQ Monitoring Station",
            entry_type="service",
        )

    @property
    def native_value(self) -> str | float | None:
        """Return the state of the sensor."""
        val = self.coordinator.data.get(self.entity_description.key)
        if val is None:
            return None

        # Expose 'date' as a string directly
        if self.entity_description.key == "date":
            return val

        # Convert other numeric values to floats
        try:
            float_val = float(val)
            if self.entity_description.key == "so2":
                return float_val * 1000.0
            return float_val
        except ValueError:
            return val

    @property
    def extra_state_attributes(self) -> dict[str, str] | None:
        """Return extra state attributes."""
        attrs = {}
        last_reading = self.coordinator.data.get("date")
        if last_reading:
            attrs["last_reading"] = last_reading
        return attrs
