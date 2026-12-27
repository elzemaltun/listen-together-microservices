"""The songs of the catalogue. The list is fixed: nothing in the app can change it."""

from dataclasses import dataclass


@dataclass
class Track:
    id: str
    title: str
    artist: str
    duration: int  # in seconds
    file_path: str


TRACKS = [
    Track(id="1", title="Canonic in F Minor", artist="Frédéric Chopin", duration=43, file_path="audio/canon-in-f-minor.mp3"),
    Track(id="2", title="Prelude in F# Minor", artist="Frédéric Chopin", duration=75, file_path="audio/prelude-op28-no16.mp3"),
    Track(id="3", title="Waltz in B-flat Major", artist="Frédéric Chopin", duration=126, file_path="audio/waltz-op34-no3.mp3"),
]


def find_track(track_id: str) -> Track | None:
    for track in TRACKS:
        if track.id == track_id:
            return track
    return None
