"""Tests for the actions of the service, without any server or HTTP. The rules are tested in test_room.py."""

import pytest

from app.domain.room import TrackNotFound
from app.application.rooms import CatalogueUnavailable, RoomNotFound, RoomService
from app.infrastructure.memory import InMemoryRoomStore
from tests.fakes import FakeCatalogue


@pytest.fixture
def catalogue() -> FakeCatalogue:
    return FakeCatalogue()


@pytest.fixture
def service(catalogue) -> RoomService:
    return RoomService(InMemoryRoomStore(), catalogue)


def test_create_room_makes_creator_host_and_participant(service):
    room = service.create_room("elzem")
    assert room.host == "elzem"
    assert room.participants == ["elzem"]
    assert len(room.code) == 6


def test_room_codes_are_unique(service):
    codes = {service.create_room(f"user{i}").code for i in range(100)}
    assert len(codes) == 100


def test_join_is_case_insensitive_on_code(service):
    room = service.create_room("elzem")
    joined = service.join_room(room.code.lower(), "marco")
    assert joined.code == room.code
    assert service.get_room(room.code).participants == ["elzem", "marco"]


def test_join_unknown_room_fails(service):
    with pytest.raises(RoomNotFound):
        service.join_room("NOPE00", "marco")


def test_add_existing_track(service):
    room = service.create_room("elzem")
    service.add_to_queue(room.code, "2")
    assert service.get_room(room.code).queue == ["2"]


def test_add_non_existent_track_fails(service):
    room = service.create_room("elzem")
    with pytest.raises(TrackNotFound):
        service.add_to_queue(room.code, "999")
    assert service.get_room(room.code).queue == []


def test_nothing_is_added_when_catalogue_is_down(service, catalogue):
    room = service.create_room("elzem")
    catalogue.is_down = True
    with pytest.raises(CatalogueUnavailable):
        service.add_to_queue(room.code, "2")
    assert service.get_room(room.code).queue == []


def test_track_ended_reported_by_every_tab_moves_only_once(service):
    room = service.create_room("elzem")
    for track_id in ["1", "2", "3"]:
        service.add_to_queue(room.code, track_id)
    seen = service.play(room.code).playback.updated_at   # the snapshot every tab saw
    service.track_ended(room.code, "1", seen)            # tab 1
    room = service.track_ended(room.code, "1", seen)     # tab 2: duplicate
    assert room.playback.track_id == "2"
    assert room.queue == ["3"]                           # only one song was used up
