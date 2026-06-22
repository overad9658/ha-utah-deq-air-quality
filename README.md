# Utah DEQ Air Quality Integration for Home Assistant

A Home Assistant Custom Integration that pulls air quality data from the Utah Department of Environmental Quality (UDEQ) monitoring stations and exposes them as native sensors.

<p align="center">
  <img src="custom_components/utah_deq_air/brand/logo.png" alt="Utah DEQ Air Quality Logo" width="200" height="200">
</p>

---

## Features

- **UI-based Config Flow**: Set up the integration directly through the Home Assistant UI.
- **Configurable Site Selection**: Choose from any of the 14 UDEQ county/station monitoring feeds:
  - Box Elder, Cache, Carbon, Davis, Duchesne, Grand, Iron, Salt Lake, Tooele, Uintah, Utah, Wasatch, Washington, and Weber.
- **Dynamic Entity Registry**: Automatically creates entities *only* for sensors active at the selected monitoring station.
- **Comprehensive Measurements**:
  - **Particulates**: PM2.5, PM2.5 24hr Avg, PM10.
  - **Gases**: Ozone (O3), Ozone 8hr Avg, Nitrogen Dioxide (NO2), NOx, Carbon Monoxide (CO), Sulfur Dioxide (SO2), Total Reactive Nitrogen (NOy).
  - **Meteorological**: Temperature, Relative Humidity, Wind Speed, Wind Direction, Solar Radiation, Barometric Pressure.
- **Automatic Unit and Class Mappings**: Uses native Home Assistant `SensorDeviceClass` configurations and handles unit conversions (e.g., converting SO2 from `ppm` to `ppb`).
- **Adjustable Polling (Options Flow)**: Respects server resources by defaulting to a **60-minute** update interval (matching UDEQ hourly updates), which you can customize dynamically (from 5 minutes to 24 hours) via the UI without restarting.
- **Local Branding**: Includes high-resolution transparent icons and logos that render directly in the Home Assistant Devices page.

---

## Local Testing & Development

To test the integration locally, a Docker Compose setup is included in the repository.

1. **Start the Home Assistant container**:

   ```bash
   docker compose up -d
   ```

2. **Access Home Assistant**:
   Navigate to `http://localhost:8123` in your web browser.

3. **Onboard & Add**:
   Complete the onboarding steps, then go to **Settings** > **Devices & Services** > **Add Integration** and search for **Utah DEQ Air Quality**.

---

## Installation

To install this integration on your production Home Assistant instance:

1. **Copy the component folder**:
   Copy the `custom_components/utah_deq_air` folder into your Home Assistant installation's `config/custom_components/` directory:

   ```text
   /config/custom_components/utah_deq_air/
   ```

2. **Restart Home Assistant**:
   Restart your Home Assistant server via **Developer Tools** > **YAML** > **Restart**.

3. **Configure the Integration**:
   - Go to **Settings** > **Devices & Services** > **Add Integration**.
   - Search for **Utah DEQ Air Quality** and follow the prompts to choose your county monitoring site.

---

## File Structure

```text
├── docker-compose.yml           # Local development Home Assistant environment
├── README.md                    # Project documentation
└── custom_components/
    └── utah_deq_air/
        ├── __init__.py          # Entry setup and options update logic
        ├── const.py             # Domain and site mapping constants
        ├── config_flow.py       # Setup config and option UI flows
        ├── coordinator.py       # Data fetching and XML parser
        ├── sensor.py            # Dynamic entity configurations
        ├── manifest.json        # Integration metadata
        ├── strings.json         # Translation schema
        ├── brand/
        │   ├── icon.png         # Local circular icon asset
        │   └── logo.png         # Local transparent logo asset
        └── translations/
            └── en.json          # English translation mappings
```

## License

This integration is open-source and available under the MIT License.
