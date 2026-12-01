"""Expose the Lovelace card and install a CMS reachability sensor."""
import logging
from pathlib import Path
from urllib.parse import urlsplit
from homeassistant.components.lovelace import LOVELACE_DATA
from homeassistant.components.lovelace.resources import ResourceStorageCollection
from homeassistant.components.http import StaticPathConfig
from .const import CARD_URL

PLATFORMS = ["binary_sensor"]
_LOGGER = logging.getLogger(__name__)

async def async_register_card(hass):
    """Register the card once without modifying YAML resources."""
    lovelace = hass.data.get(LOVELACE_DATA)
    resources = getattr(lovelace, "resources", None)
    if not isinstance(resources, ResourceStorageCollection):
        _LOGGER.warning("Lovelace storage resources unavailable; add %s as a module manually", CARD_URL)
        return
    await resources.async_get_info()
    if any(urlsplit(item.get("url", "")).path == CARD_URL for item in resources.async_items()):
        return
    await resources.async_create_item({"url": CARD_URL, "res_type": "module"})


async def async_setup(hass, config):
    card = Path(__file__).parent / "frontend" / "xibo-player-card.js"
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(card), cache_headers=False)])
    await async_register_card(hass)
    return True

async def async_setup_entry(hass, entry):
    entry.async_on_unload(entry.add_update_listener(async_update_options))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_update_options(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)

async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
