"""Expose the Lovelace card and install a CMS reachability sensor."""
from pathlib import Path
from homeassistant.components.http import StaticPathConfig
from .const import CARD_URL

PLATFORMS = ["binary_sensor"]

async def async_setup(hass, config):
    card = Path(__file__).parent / "frontend" / "xibo-player-card.js"
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(card), cache_headers=False)])
    return True

async def async_setup_entry(hass, entry):
    entry.async_on_unload(entry.add_update_listener(async_update_options))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_update_options(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)

async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
