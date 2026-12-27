"""Asks catalogue-service about songs, over HTTP."""

from urllib.parse import quote

import httpx

from app.application.rooms import CatalogueUnavailable
from app.application.ports import Catalogue

TIMEOUT = 1.0  # seconds to connect, and again to wait for the answer: about 2 s at most


class CatalogueClient(Catalogue):
    def __init__(self, url: str) -> None:
        self._http = httpx.Client(base_url=url, timeout=TIMEOUT)

    def has_track(self, track_id: str) -> bool:
        try:
            response = self._http.get(f"/catalogue/{quote(track_id, safe='')}")
        except httpx.TransportError:
            # not running, or too slow
            raise CatalogueUnavailable()
        if response.is_server_error:
            raise CatalogueUnavailable()
        return response.status_code == 200
