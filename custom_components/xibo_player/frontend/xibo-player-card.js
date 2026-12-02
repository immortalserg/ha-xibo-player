/* Home Assistant Xibo PWA viewer. This is an iframe adapter, not an XMDS renderer. */
const XIBO_CARD_VERSION = "0.1.2";

function xiboSafeUrl(input) {
  if (typeof input !== "string" || !input.trim()) return "";
  try {
    const url = new URL(input.trim());
    if (!["http:", "https:"].includes(url.protocol) || url.username || url.password || url.search || url.hash) return "";
    return url.href;
  } catch (_) { return ""; }
}

class XiboPlayerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode: "open"});
    this._config = {};
    this._hass = null;
  }

  static getStubConfig() { return {name: "Xibo display", player_url: "", fullscreen: true, show_controls: true}; }
  static getConfigElement() { return document.createElement("xibo-player-card-editor"); }

  setConfig(config) {
    if (!config || typeof config !== "object") throw new Error("Missing card config");
    if (config.player_url && !xiboSafeUrl(config.player_url)) throw new Error("player_url must use HTTP(S) without credentials, query or fragment");
    if (config.display_id != null && config.display_id !== "" && !/^[1-8]$/.test(String(config.display_id))) throw new Error("display_id must be 1–8 or empty");
    this._config = {fullscreen: true, show_controls: true, ...config};
    this._render();
  }

  set hass(value) { this._hass = value; this._render(); }
  connectedCallback() { this._render(); }
  getCardSize() { return this._config.fullscreen ? 12 : 7; }

  _getUrl() {
    const specified = xiboSafeUrl(this._config.player_url);
    const entity = this._config.entity && this._hass?.states?.[this._config.entity];
    const base = specified || xiboSafeUrl(entity?.attributes?.player_url);
    if (!base || !this._config.display_id) return base;
    const url = new URL(base);
    url.port = String(8089 + Number(this._config.display_id));
    return url.href;
  }

  _render() {
    if (!this.isConnected) return;
    const url = this._getUrl();
    const fullscreen = this._config.fullscreen !== false;
    const controls = this._config.show_controls !== false;
    const signature = JSON.stringify([url, fullscreen, controls, this._config.name]);
    if (signature === this._signature) return;
    this._signature = signature;
    this.shadowRoot.innerHTML = `
      <style>
        :host{display:block;width:100%}
        ha-card{background:#101418;overflow:hidden;border-radius:var(--ha-card-border-radius,12px)}
        .screen{position:relative;width:100%;aspect-ratio:16/9;background:#0d0f12}
        .screen.fill{height:100dvh;aspect-ratio:auto}
        iframe{width:100%;height:100%;border:0;display:block;background:#111}
        .info{height:100%;box-sizing:border-box;display:grid;place-items:center;color:#fff;padding:20px;text-align:center}
        .toolbar{position:absolute;z-index:2;right:12px;top:12px;display:flex;gap:8px;opacity:.15}
        .screen:hover .toolbar,.toolbar:focus-within{opacity:1}
        button{cursor:pointer;border:1px solid #627384;background:#202936ef;color:white;border-radius:6px;padding:8px}
        button:focus-visible{outline:2px solid #58b4ff}
        .warning{position:absolute;bottom:0;left:0;right:0;color:#ffe4a8;background:#101010db;padding:10px;font-size:12px}
      </style><ha-card><div class="screen"></div></ha-card>`;
    const screen = this.shadowRoot.querySelector(".screen");
    screen.classList.toggle("fill", fullscreen);
    if (url) {
      const frame = document.createElement("iframe");
      frame.title = String(this._config.name || "Xibo player");
      frame.src = url;
      frame.setAttribute("allow", "autoplay; fullscreen; picture-in-picture; screen-wake-lock");
      frame.setAttribute("allowfullscreen", "");
      frame.setAttribute("loading", "eager");
      frame.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
      screen.append(frame);
    } else {
      const info = document.createElement("div");
      info.className = "info";
      info.textContent = "Configure player_url or an entity with a player_url attribute. The PWA engine must be hosted separately.";
      screen.append(info);
    }
    if (controls) {
      const toolbar = document.createElement("div");
      toolbar.className = "toolbar";
      const full = document.createElement("button");
      full.textContent = "⛶ Fullscreen";
      full.title = "Enter fullscreen after a user click";
      full.addEventListener("click", () => screen.requestFullscreen?.().catch(() => {}));
      toolbar.append(full);
      if (url) {
        const open = document.createElement("button");
        open.textContent = "↗ Open player";
        open.title = "Open directly if embedding is blocked";
        open.addEventListener("click", () => window.open(url, "_blank", "noopener,noreferrer"));
        toolbar.append(open);
      }
      screen.append(toolbar);
    }
    if (url && location.protocol === "https:" && url.startsWith("http:")) {
      const warning = document.createElement("div");
      warning.className = "warning";
      warning.textContent = "Mixed content blocked: use HTTPS for the player when Home Assistant uses HTTPS.";
      screen.append(warning);
    }
  }
}

class XiboPlayerCardEditor extends HTMLElement {
  constructor() {
    super();
    this._config = {};
    this.attachShadow({mode:"open"});
  }
  setConfig(config) { this._config = {...config}; this._render(); }
  set hass(value) { this._hass = value; }
  connectedCallback() { this._render(); }
  _render() {
    if (!this.isConnected) return;
    const root = this.shadowRoot;
    root.innerHTML = `<style>:host{display:block;padding:12px}label{display:grid;gap:5px;margin:0 0 12px}input[type=text],input[type=url]{width:100%;box-sizing:border-box;padding:10px;background:var(--card-background-color);color:var(--primary-text-color);border:1px solid var(--divider-color,#999);border-radius:6px}</style>`;
    for (const [field,title,type] of [
      ["name","Display name","text"],
      ["player_url","PWA player URL","url"],
      ["display_id","Independent display slot (1–8; empty = existing display)","text"],
      ["entity","Optional CMS connection binary sensor","text"]
    ]) {
      const label = document.createElement("label");
      label.textContent = title;
      const input = document.createElement("input");
      input.type = type;
      input.value = this._config[field] || "";
      input.addEventListener("change", () => this._update(field, input.value));
      label.append(input);
      root.append(label);
    }
    for (const [field,title] of [
      ["fullscreen","Fill screen in panel view"],
      ["show_controls","Show fullscreen / open buttons"]
    ]) {
      const label = document.createElement("label");
      const check = document.createElement("input");
      check.type = "checkbox";
      check.checked = this._config[field] !== false;
      check.addEventListener("change", () => this._update(field, check.checked));
      label.append(check, document.createTextNode(title));
      root.append(label);
    }
  }
  _update(field,value) {
    this._config = {...this._config, [field]:value};
    this.dispatchEvent(new CustomEvent("config-changed", {detail:{config:this._config},bubbles:true,composed:true}));
  }
}
if (!customElements.get("xibo-player-card")) customElements.define("xibo-player-card",XiboPlayerCard);
if (!customElements.get("xibo-player-card-editor")) customElements.define("xibo-player-card-editor",XiboPlayerCardEditor);
window.customCards = window.customCards || [];
if (!window.customCards.some(card => card.type === "xibo-player-card")) {
  window.customCards.push({type:"xibo-player-card",name:"Xibo Browser Player",description:"Embed a hosted Xibo PWA player in a Lovelace view"});
}
console.info("Xibo Player Card "+XIBO_CARD_VERSION);
