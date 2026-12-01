"""Xibo CMS HTTP reachability, not actual media playback status."""
import logging
from datetime import timedelta
from aiohttp import ClientError, ClientTimeout
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator
from .const import CONF_CMS_URL, CONF_PLAYER_URL, DOMAIN

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass, entry, async_add_entities):
    settings = {**entry.data, **entry.options}
    session = async_get_clientsession(hass)
    async def ping():
        try:
            async with session.get(settings[CONF_CMS_URL] + "/", timeout=ClientTimeout(total=8), allow_redirects=True) as response:
                return response.status < 500
        except (ClientError, TimeoutError, ValueError):
            return False
    coordinator = DataUpdateCoordinator(hass, _LOGGER, name=f"{entry.title} CMS connection", update_method=ping, update_interval=timedelta(seconds=60))
    await coordinator.async_refresh()
    async_add_entities([XiboCmsOnline(coordinator, entry, settings)])

class XiboCmsOnline(CoordinatorEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_has_entity_name = True
    _attr_name = "CMS connection"

    def __init__(self, coordinator, entry, settings):
        super().__init__(coordinator)
        self._settings = settings
        self._attr_unique_id = f"{entry.entry_id}_cms_connection"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": settings.get("name", entry.title),
            "manufacturer": "Xibo",
            "model": "CMS HTTP connection",
        }

    @property
    def is_on(self):
        return bool(self.coordinator.data)

    @property
    def extra_state_attributes(self):
        return {
            "cms_url": self._settings[CONF_CMS_URL],
            "player_url": self._settings[CONF_PLAYER_URL],
            "status_note": "HTTP reachability only; player playback not monitored",
        }
