"""Stand-ins for other services, so the backend tests run without them."""

from app.application.rooms import CatalogueUnavailable
from app.application.ports import Catalogue

class FakeCatalogue(Catalogue):
    """Stands for CatalogueClient: knows songs 1, 2 and 3."""
    def __init__(self):
        self.is_down = False

    def has_track(self, track_id: str) -> bool:
        if self.is_down:
            raise CatalogueUnavailable()
        return track_id in ["1", "2", "3"]
