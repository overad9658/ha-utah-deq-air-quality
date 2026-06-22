"""Data update coordinator for Utah DEQ Air Quality integration."""
from datetime import timedelta
import logging
import xml.etree.ElementTree as ET

import aiohttp

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

_LOGGER = logging.getLogger(__name__)

class UtahDaqDataUpdateCoordinator(DataUpdateCoordinator[dict[str, str | None]]):
    """Class to manage fetching Utah DEQ Air Quality data."""

    def __init__(
        self,
        hass: HomeAssistant,
        session: aiohttp.ClientSession,
        site_id: str,
        site_name: str,
        update_interval_mins: int,
    ) -> None:
        """Initialize coordinator."""
        self.site_id = site_id
        self.site_name = site_name
        self.session = session

        super().__init__(
            hass,
            _LOGGER,
            name=f"Utah DEQ Air Quality {site_name}",
            update_interval=timedelta(minutes=update_interval_mins),
        )

    async def _async_update_data(self) -> dict[str, str | None]:
        """Fetch data from the XML feed."""
        url = f"https://air.utah.gov/xmlFeed.php?id={self.site_id}"
        try:
            async with self.session.get(url, timeout=10) as response:
                if response.status != 200:
                    raise UpdateFailed(f"Error fetching data: {response.status}")
                text = await response.text()
        except Exception as err:
            raise UpdateFailed(f"Communication error: {err}") from err

        try:
            root = ET.fromstring(text)
            # The first <data> block has the latest measurements
            data_element = root.find(".//site/data")
            if data_element is None:
                raise UpdateFailed("No data element found in XML feed")

            data: dict[str, str | None] = {}
            for child in data_element:
                tag = child.tag
                val = child.text
                if val is not None:
                    val = val.strip()
                # Empty tags in XML are represented as empty string or whitespace
                if not val:
                    data[tag] = None
                else:
                    data[tag] = val

            # Keep track of the site name reported by XML if any
            site_name_element = root.find(".//site/name")
            if site_name_element is not None and site_name_element.text:
                data["site_name_xml"] = site_name_element.text.strip()
            else:
                data["site_name_xml"] = self.site_name

            return data
        except ET.ParseError as err:
            raise UpdateFailed(f"Failed to parse XML: {err}") from err
