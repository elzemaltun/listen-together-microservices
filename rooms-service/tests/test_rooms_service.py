"""Tests for the actions of the service, without any server or HTTP. The rules are tested in test_room.py."""

import pytest

from app.application.rooms import RoomService
from app.infrastructure.memory import InMemoryRoomStore
from tests.fakes import FakeCatalogue


@pytest.fixture
def service() -> RoomService:
    return RoomService(InMemoryRoomStore(), FakeCatalogue())


def test_create_room_makes_creator_host_and_participant(service):
    room = service.create_room("elzem")
    assert room.host == "elzem"
    assert room.participants == ["elzem"]
    assert len(room.code) == 6


def test_join_is_case_insensitive_on_code(service):
    room = service.create_room("elzem")
    joined = service.join_room(room.code.lower(), "marco")
    assert joined.code == room.code
    assert service.get_room(room.code).participants == ["elzem", "marco"]


def test_track_ended_reported_by_every_tab_moves_only_once(service):
    room = service.create_room("elzem")
    for track_id in ["1", "2", "3"]:
        service.add_to_queue(room.code, track_id)
    seen = service.play(room.code).playback.updated_at   # the snapshot every tab saw
    service.track_ended(room.code, "1", seen)            # tab 1
    room = service.track_ended(room.code, "1", seen)     # tab 2: duplicate
    assert room.playback.track_id == "2"
    assert room.queue == ["3"]                           # only one song was used up
