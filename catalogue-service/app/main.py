"""Catalogue service: knows which songs exist and gives out their MP3 files.

It knows nothing about rooms, queues or votes.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles

from app.tracks import TRACKS, Track, find_track

app = FastAPI(title="Catalogue service")

# The MP3 files, e.g. /audio/waltz-op34-no3.mp3
app.mount("/audio", StaticFiles(directory="audio"), name="audio")


@app.get("/catalogue")
def list_tracks() -> list[Track]:
    return TRACKS


@app.get("/catalogue/{track_id}")
def get_track(track_id: str) -> Track:
    # The rooms use this to ask "does this song exist?": 200 means yes, 404 means no
    track = find_track(track_id)
    if track is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Track not found")
    return track
