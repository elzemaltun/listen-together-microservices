from abc import ABC, abstractmethod

from app.domain.room import Room

class RoomStore(ABC):
    @abstractmethod
    def get(self, code:str) -> Room | None: ...
    @abstractmethod
    def save(self, room: Room) -> None: ...
    @abstractmethod
    def exists(self, code: str) -> bool: ...

class Catalogue(ABC):
    @abstractmethod
    def has_track(self, track_id: str) -> bool: ...
