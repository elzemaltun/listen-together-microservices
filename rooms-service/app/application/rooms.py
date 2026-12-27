"""Service layer: one method per action. Loads the room, lets the room apply its own rules, saves it.

This file knows nothing about HTTP or about how rooms are stored.
"""

import secrets
import string

from app.domain.room import Room, TrackNotFound
from app.application.ports import RoomStore, Catalogue

CODE_ALPHABET = string.ascii_uppercase + string.digits
CODE_LENGTH = 6
ATTEMPTS = 5


class RoomNotFound(Exception):
    pass


class CatalogueUnavailable(Exception):
    pass


class VersionConflict(Exception):
    # docstring is not a comment, the text below can be seen by python
    """Raised by a store when someone else saved the room after we read it."""


def retry_on_conflict(method):
        # custom decorator
        """Runs the method again if another backend tries to save the room at the same time"""
        def wrapper(*args, **kwargs):
            for attempt in range(ATTEMPTS):
                try:
                    return method(*args, **kwargs)
                except VersionConflict:
                    if attempt == ATTEMPTS - 1:
                        raise # give up after 5 tries
        return wrapper

class RoomService:
    def __init__(self, store: RoomStore, catalogue: Catalogue) -> None:
        self._store = store
        self._catalogue = catalogue

    def create_room(self, username: str) -> Room:
        code = self._new_code()
        room = Room(code=code, host=username, participants=[username])
        self._store.save(room)
        return room

    @retry_on_conflict
    def join_room(self, code: str, username: str) -> Room:
        room = self.get_room(code)
        room.join(username)
        self._store.save(room)
        return room

    def get_room(self, code: str) -> Room:
        room = self._store.get(code.upper())
        if room is None:
            raise RoomNotFound(code)
        return room

    @retry_on_conflict
    def add_to_queue(self, code: str, track_id: str) -> Room:
        room = self.get_room(code)
        if not self._catalogue.has_track(track_id):
            raise TrackNotFound(track_id)
        room.add_track(track_id)
        self._store.save(room)
        return room

    @retry_on_conflict
    def remove_from_queue(self, code: str, track_id: str) -> Room:
        room = self.get_room(code)
        room.remove_track(track_id)
        self._store.save(room)
        return room

    def _new_code(self) -> str:
        while True:
            code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
            if not self._store.exists(code):
                return code

    @retry_on_conflict
    def play(self, code: str) -> Room:
        room = self.get_room(code)
        room.play()
        self._store.save(room)
        return room

    @retry_on_conflict
    def pause(self, code: str) -> Room:
        room = self.get_room(code)
        room.pause()
        self._store.save(room)
        return room

    @retry_on_conflict
    def skip(self, code: str) -> Room:
        room = self.get_room(code)
        room.skip()
        self._store.save(room)
        return room

    @retry_on_conflict
    def vote_skip(self, code: str, username: str) -> Room:
        room = self.get_room(code)
        room.vote_skip(username)
        self._store.save(room)
        return room

    @retry_on_conflict
    def track_ended(self, code: str, track_id: str, updated_at: float) -> Room:
        room = self.get_room(code)
        if room.is_current(track_id, updated_at):
            room.skip()
            self._store.save(room)
        return room
