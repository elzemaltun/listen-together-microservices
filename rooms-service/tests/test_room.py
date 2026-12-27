"""Unit tests for the rules of a room. They need no service, storage or HTTP."""

import time

import pytest

from app.domain.room import NoTracksInQueue, NotInRoom, Room, TrackNotFound, UsernameTaken


@pytest.fixture
def room() -> Room:
    return Room(code="ABC123", host="elzem", participants=["elzem", "marco", "giulia"], queue=["1", "2", "3"])


@pytest.fixture
def clock(monkeypatch):
    now = [1000.0]  # the fake clock
    monkeypatch.setattr(time, "time", lambda: now[0])  # time.time() now returns now[0]
    return now


def test_join_adds_participant(room):
    room.join("luca")
    assert room.participants == ["elzem", "marco", "giulia", "luca"]


def test_join_with_taken_username_fails(room):
    with pytest.raises(UsernameTaken):
        room.join("marco")


def test_added_track_goes_to_the_end_of_the_queue(room):
    room.add_track("1")
    assert room.queue == ["1", "2", "3", "1"]


def test_remove_track(room):
    room.remove_track("2")
    assert room.queue == ["1", "3"]


def test_remove_track_that_is_not_in_the_queue_fails(room):
    with pytest.raises(TrackNotFound):
        room.remove_track("99")


def test_play_takes_the_first_track_of_the_queue(room):
    room.play()
    assert room.playback.is_playing is True
    assert room.playback.track_id == "1"
    assert room.queue == ["2", "3"]


def test_play_with_empty_queue_fails():
    room = Room(code="ABC123", host="elzem", participants=["elzem"])
    with pytest.raises(NoTracksInQueue):
        room.play()


def test_resume_continues_from_paused_position(room, clock):
    room.play()
    clock[0] = 1010.0
    room.pause()
    assert room.playback.is_playing is False
    assert room.playback.position == 10.0   # 10 seconds played

    clock[0] = 1060.0                       # 50 seconds later, resume
    room.play()
    assert room.playback.position == 10.0   # still 10
    assert room.playback.updated_at == 1060.0

    clock[0] = 1075.0                       # 15 seconds later, pause
    room.pause()
    assert room.playback.position == 25.0


def test_skip_moves_to_the_next_track(room):
    room.play()
    room.skip()
    assert room.playback.track_id == "2"
    assert room.playback.is_playing is True


def test_skipping_the_last_track_stops_playback(room):
    room.queue = ["1"]
    room.play()
    room.skip()
    assert room.playback.track_id is None
    assert room.playback.is_playing is False


def test_track_is_skipped_when_more_than_half_vote(room):
    room.play()
    room.vote_skip("elzem")
    assert room.playback.track_id == "1"    # 1 of 3: not enough
    room.vote_skip("marco")
    assert room.playback.track_id == "2"    # 2 of 3: skipped
    assert room.votes_to_skip == []         # the next song starts without votes


def test_voting_twice_counts_once(room):
    room.play()
    room.vote_skip("elzem")
    room.vote_skip("elzem")
    assert room.votes_to_skip == ["elzem"]
    assert room.playback.track_id == "1"


def test_only_participants_can_vote(room):
    with pytest.raises(NotInRoom):
        room.vote_skip("stranger")


def test_playback_is_not_current_after_moving_on(room, clock):
    room.play()
    assert room.is_current("1", updated_at=1000.0) is True
    clock[0] = 1043.0
    room.skip()
    assert room.is_current("1", updated_at=1000.0) is False
