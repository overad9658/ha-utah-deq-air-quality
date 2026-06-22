"""Config flow for Utah DEQ Air Quality integration."""
import xml.etree.ElementTree as ET
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN, SITES

class UtahDaqFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Utah DEQ Air Quality."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            site_id = user_input["site_id"]
            site_name = SITES[site_id]

            # Verify that we can fetch this site
            session = async_get_clientsession(self.hass)
            url = f"https://air.utah.gov/xmlFeed.php?id={site_id}"
            try:
                async with session.get(url, timeout=10) as response:
                    if response.status == 200:
                        text = await response.text()
                        # Simple XML validation
                        ET.fromstring(text)
                    else:
                        errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "cannot_connect"

            if not errors:
                # Unique ID based on site_id
                await self.async_set_unique_id(site_id)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=f"Utah DEQ: {site_name}",
                    data={
                        "site_id": site_id,
                        "site_name": site_name,
                    },
                )

        # Sort sites by display name for user convenience
        sorted_sites = {k: SITES[k] for k in sorted(SITES, key=lambda x: SITES[x])}

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required("site_id"): vol.In(sorted_sites),
            }),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Get the options flow for this handler."""
        return UtahDaqOptionsFlowHandler()

class UtahDaqOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for Utah DEQ Air Quality."""

    async def async_step_init(self, user_input=None):
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        # Default to 60 minutes
        current_interval = self.config_entry.options.get("update_interval", 60)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Optional(
                    "update_interval",
                    default=current_interval,
                ): vol.All(vol.Coerce(int), vol.Range(min=5, max=1440)),
            }),
        )

