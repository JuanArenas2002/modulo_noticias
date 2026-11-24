"""Medios de una noticia: qué URL se acepta para cada tipo y de qué plataforma es un enlace.

Solo se guarda la URL: nada de HTML incrustado (iframes/scripts de terceros). El frontend arma el reproductor
a partir del proveedor y del id, y no carga nada externo hasta que el lector lo pide.
"""
import re
from urllib.parse import urlparse

from app.shared.exceptions import InvalidDataError

INTERNAL_IMAGE = re.compile(r"^/media/news/\d+-[0-9a-f]{16}\.(jpg|png|webp)$")  # subidas por el propio backend
PROVIDERS = {  # dominio (sin www.) -> proveedor
    "youtube.com": "youtube", "m.youtube.com": "youtube", "youtu.be": "youtube", "youtube-nocookie.com": "youtube",
    "vimeo.com": "vimeo", "player.vimeo.com": "vimeo",
    "facebook.com": "facebook", "fb.watch": "facebook", "m.facebook.com": "facebook",
    "instagram.com": "instagram",
    "tiktok.com": "tiktok", "vm.tiktok.com": "tiktok",
    "x.com": "x", "twitter.com": "x",
    "linkedin.com": "linkedin",
}


def provider_of(url: str) -> str | None:
    host = (urlparse(url).hostname or "").lower().removeprefix("www.")
    return PROVIDERS.get(host)


def check_media_url(kind: str, url: str) -> str:
    """Devuelve la URL limpia o lanza InvalidDataError. Imágenes: solo las subidas al portal."""
    url = url.strip()
    if kind == "image":
        if not INTERNAL_IMAGE.fullmatch(url):
            raise InvalidDataError("Las imágenes de la galería deben subirse al portal")
        return url
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise InvalidDataError(f"Enlace no válido: {url[:80]}")
    return url
