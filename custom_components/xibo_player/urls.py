"""HTTP(S) URL validation shared by the configuration flow."""
from urllib.parse import urlsplit, urlunsplit

def normalize_url(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Missing URL")
    value = value.strip()
    if any(ord(c) < 33 for c in value) or "\\" in value:
        raise ValueError("Invalid URL character")
    try:
        p = urlsplit(value)
        hostname = p.hostname
        port = p.port
    except ValueError as exc:
        raise ValueError("Invalid URL") from exc
    if p.scheme not in ("http", "https") or not hostname or p.username is not None or p.password is not None or p.query or p.fragment or port == 0:
        raise ValueError("Only HTTP(S) URLs without credentials, queries or fragments")
    return urlunsplit((p.scheme, p.netloc.lower(), p.path.rstrip("/"), "", ""))

def player_url(value: str) -> str:
    normalized = normalize_url(value)
    return normalized + ("/" if value.strip().endswith("/") else "")

def default_player_url(cms_url: str) -> str:
    return normalize_url(cms_url) + "/player/pwa/"
