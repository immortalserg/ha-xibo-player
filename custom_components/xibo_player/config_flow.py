"""Home Assistant UI configuration: CMS and separately deployed PWA."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from .const import DOMAIN, CONF_CMS_URL, CONF_PLAYER_URL
from .urls import normalize_url, player_url, default_player_url

def schema(defaults=None):
    d = defaults or {}
    return vol.Schema({
        vol.Required("name", default=d.get("name", "Xibo CMS")): str,
        vol.Required(CONF_CMS_URL, default=d.get(CONF_CMS_URL, "")): str,
        vol.Optional(CONF_PLAYER_URL, default=d.get(CONF_PLAYER_URL, "")): str,
    })

def parse(data):
    cms = normalize_url(data[CONF_CMS_URL])
    player = player_url(data[CONF_PLAYER_URL]) if data.get(CONF_PLAYER_URL) else default_player_url(cms)
    name = data["name"].strip()
    if not name:
        raise ValueError("Name required")
    return {"name": name, CONF_CMS_URL: cms, CONF_PLAYER_URL: player}

class XiboPlayerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is None:
            return self.async_show_form(step_id="user", data_schema=schema())
        try:
            values = parse(user_input)
        except (ValueError, KeyError):
            return self.async_show_form(step_id="user", data_schema=schema(user_input), errors={"base": "invalid_url"})
        await self.async_set_unique_id(values[CONF_CMS_URL].lower())
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title=values["name"], data=values)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return XiboPlayerOptionsFlow()

class XiboPlayerOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        entry = self.config_entry
        if user_input is None:
            return self.async_show_form(step_id="init", data_schema=schema({**entry.data, **entry.options}))
        try:
            values = parse(user_input)
            if values[CONF_CMS_URL] != entry.data[CONF_CMS_URL]:
                raise ValueError("CMS URL is fixed; re-add integration to change it")
        except (ValueError, KeyError):
            return self.async_show_form(step_id="init", data_schema=schema(user_input), errors={"base": "invalid_url"})
        return self.async_create_entry(title="", data=values)
