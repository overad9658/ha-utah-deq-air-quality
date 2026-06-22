"""The Utah DEQ Air Quality integration."""
from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN, PLATFORMS
from .coordinator import UtahDaqDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the Utah DEQ Air Quality component."""
    return True

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Utah DEQ Air Quality from a config entry."""
    site_id = entry.data["site_id"]
    site_name = entry.data["site_name"]

    # Read update interval from options, default to 60 minutes
    update_interval_mins = entry.options.get("update_interval", 60)

    session = async_get_clientsession(hass)
    coordinator = UtahDaqDataUpdateCoordinator(
        hass, session, site_id, site_name, update_interval_mins
    )

    # Fetch initial data so we populate entities on startup
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Listen for options updates
    entry.async_on_unload(entry.add_update_listener(async_update_listener))

    return True

async def async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Update options listener."""
    coordinator: UtahDaqDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    update_interval_mins = entry.options.get("update_interval", 60)
    coordinator.update_interval = timedelta(minutes=update_interval_mins)
    _LOGGER.debug("Updated update interval to %d minutes", update_interval_mins)

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok
