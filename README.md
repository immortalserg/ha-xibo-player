# Home Assistant Xibo Browser Player

[![Tests](https://github.com/immortalserg/ha-xibo-player/actions/workflows/validate.yml/badge.svg)](https://github.com/immortalserg/ha-xibo-player/actions/workflows/validate.yml)

**Experimental 0.1.1.** Custom Home Assistant integration and Lovelace card for a *separately hosted* Xibo-compatible browser player.

## Features

- Home Assistant configuration flow for the Xibo CMS URL and deployed browser PWA URL.
- `binary_sensor` for CMS **HTTP availability** with a `player_url` attribute (not actual player/media status).
- `custom:xibo-player-card`: browser iframe, fullscreen button, kiosk sizing, optional toolbar.
- Visual Lovelace card editor, Russian / English configuration text.
- Each TV can use a separate Home Assistant dashboard view and its own browser storage.

## Player engine (important)

The integration does **not** implement XMDS, playback or offline storage itself. Use the existing, open-source [xiboplayer PWA](https://github.com/xiboplayer/xiboplayer/tree/main/packages/pwa) for these features. Upstream xiboplayer supports Xibo layouts, XMDS/REST, schedules, caching, registration and media playback.

**Xibo CMS Home Assistant add-on 0.2.2 or newer** packages the pinned PWA under `http://HOME_ASSISTANT_IP:8088/player/pwa/`. Install/update it from [immortalserg/ha-apps](https://github.com/immortalserg/ha-apps) after its container image is published. With older CMS add-on versions you must [deploy the PWA separately](https://www.xiboplayer.org/docs/players/pwa). To embed the PWA in Home Assistant set `pwa_frame_origins` in Xibo CMS add-on settings to your Home Assistant origin, e.g. `http://192.168.1.20:8123` or `https://ha.example.org` (not the whole dashboard path). Restart the CMS add-on to apply the framing policy.

## Install into Home Assistant

1. In HACS add `https://github.com/immortalserg/ha-xibo-player` as a **custom integration** repository and install Xibo Browser Player (or manually copy `custom_components/xibo_player` to `/config/custom_components/xibo_player`).
2. Restart HA. Go to **Settings → Devices & services → Add integration → Xibo Browser Player**; configure CMS and the already deployed PWA URL.
3. The integration automatically registers `/xibo_player/xibo-player-card.js` as a JavaScript module in Lovelace storage mode, without duplicating an existing resource. Refresh the browser. If using YAML resource mode, add the URL manually under `lovelace.resources` with `type: module`.
4. Create a dedicated dashboard and `panel: true` view. Example:

```yaml
views:
  - title: Screen 1
    path: screen1
    panel: true
    cards:
      - type: custom:xibo-player-card
        name: Restaurant 1
        player_url: https://cms.example.org/player/pwa/
        fullscreen: true
        show_controls: false
```

You can omit `player_url` and use `entity: binary_sensor.xibo_cms_connection` instead (confirm actual entity ID). Another example is at [examples/restaurant.yaml](examples/restaurant.yaml).

### Register displays

Each **physical TV browser** opens its own HA Lovelace screen. Configure PWA CMS address and CMS Server Key in that PWA's initial setup; authorize its registered display in **Xibo CMS → Displays**. Do **not** put the server key, API client secret, or CMS admin credentials in Lovelace YAML or URLs.

Run a kiosk-capable browser in kiosk/fullscreen mode. The card's fullscreen button requires a user click; to hide the Home Assistant sidebar/header you may use a separate kiosk-mode frontend integration. Two physical browsers have separate local storage and can register as separate displays.

## Practical limitations

- An HA page loaded over HTTPS cannot embed an HTTP PWA (mixed content). Use HTTPS for both.
- A player webserver may send `X-Frame-Options` or `Content-Security-Policy: frame-ancestors` that blocks embedding. Configure its framing policy for the HA origin or open the player URL **directly** in a kiosk browser.
- Third-party iframe storage, service workers, autoplay and Wake Lock vary across TV browsers. Test each model before production use.
- The current companion CMS add-on exposes XMR TCP 9505 but does not publish XMR WebSocket 8080; expect polling unless the CMS is upgraded.
- A successful iframe load is **not** evidence that the Xibo schedule or media works.
- No passwords or CMS server keys are stored by this integration.

## Next steps

The [CMS add-on 0.2.2 change](https://github.com/immortalserg/ha-apps/pull/12) bundles PWA. Remaining: confirm published image and test real screen registration, multiple independent screens, layouts and XMR against the running CMS, then expose an authenticated screen-health bridge.

## License

Adapter: [MIT](LICENSE). Upstream Xibo CMS: AGPL-3.0-or-later; external xiboplayer engine: AGPL-3.0-or-later and owned by its respective authors. This is not an official product of Xibo Signage.
