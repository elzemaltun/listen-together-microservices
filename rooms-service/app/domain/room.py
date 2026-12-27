"""The Room and its rules: who can join, what plays next, when a vote skips a song.

This file knows nothing about HTTP, databases or other services.
"""

import time
from dataclasses import dataclass, field


class UsernameTaken(Exception):
    pass


class NotInRoom(Exception):
    pass


class TrackNotFound(Exception):
    pass


class NoTracksInQueue(Exception):
    pass


@dataclass
class Playback:
    track_id: str | None = None
    is_playing: bool = False
    position: float = 0.0 # in seconds in the song
    updated_at: float = 0.0 # timestamp in seconds when the position was last saved


@dataclass
class Room:
    code: str
    host: str
    participants: list[str] = field(default_factory=list)
    queue: list[str] = field(default_factory=list) # holds only track ids
    playback: Playback = field(default_factory=Playback)
    votes_to_skip: list[str] = field(default_factory=list) # holds usernames of people who voted to skip the current track
    version: int = 0 # how many times room saved

    def join(self, username: str) -> None:
        if username in self.participants:
            raise UsernameTaken(username)
        self.participants.append(username)

    def add_track(self, track_id: str) -> None:
        self.queue.append(track_id)

    def remove_track(self, track_id: str) -> None:
        if track_id not in self.queue:
            raise TrackNotFound(track_id)
        self.queue.remove(track_id)

    def play(self) -> None:
        if self.playback.track_id is None:
            self.skip() # nothing loaded yet: take the first song of the queue
            if self.playback.track_id is None:
                raise NoTracksInQueue()
        self.playback.is_playing = True
        self.playback.updated_at = time.time()

    def pause(self) -> None:
        if self.playback.is_playing:
            self.playback.position += time.time() - self.playback.updated_at
            self.playback.is_playing = False
            self.playback.updated_at = time.time()

    def skip(self) -> None:
        """Moves to the next song of the queue, or stops if the queue is empty."""
        self.votes_to_skip.clear()
        if not self.queue:
            self.playback = Playback()
            return
        self.playback.track_id = self.queue.pop(0)
        self.playback.position = 0.0
        self.playback.updated_at = time.time()

    def vote_skip(self, username: str) -> None:
        if username not in self.participants:
            raise NotInRoom(username)
        if username not in self.votes_to_skip:
            self.votes_to_skip.append(username)
        if len(self.votes_to_skip) > len(self.participants) / 2: # more than half
            self.skip()

    def is_current(self, track_id: str, updated_at: float) -> bool:
        """Every tab reports when a song ends. Only the first report is about the current playback:
        after it we move to the next song, so track_id and updated_at change."""
        playback = self.playback
        return playback.is_playing and playback.track_id == track_id and playback.updated_at == updated_at
