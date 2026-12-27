from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.tracks import TRACKS

client = TestClient(app)


def test_lists_all_tracks():
    response = client.get("/catalogue")
    assert response.status_code == 200
    assert [track["id"] for track in response.json()] == ["1", "2", "3"]


def test_finds_one_track():
    response = client.get("/catalogue/3")
    assert response.status_code == 200
    assert response.json()["title"] == "Waltz in B-flat Major"


def test_unknown_track_is_not_found():
    assert client.get("/catalogue/99").status_code == 404


def test_every_track_has_its_audio_file():
    for track in TRACKS:
        assert Path(track.file_path).is_file()


def test_audio_supports_seeking():
    # The browser asks for part of the file when it jumps into a song
    response = client.get("/audio/waltz-op34-no3.mp3", headers={"Range": "bytes=0-99"})
    assert response.status_code == 206  # 206 = Partial Content
    assert len(response.content) == 100
