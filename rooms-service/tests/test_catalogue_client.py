"""Tests for the HTTP call to catalogue-service, against a tiny real server."""

import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from app.infrastructure.catalogue_client import CatalogueClient
from app.application.rooms import CatalogueUnavailable


class TinyCatalogue(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/catalogue/slow":
            time.sleep(1.5)  # longer than the client waits
        statuses = {"/catalogue/3": 200, "/catalogue/broken": 500}
        self.send_response(statuses.get(self.path, 404))
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):
        pass  # keep the test output clean


@pytest.fixture
def server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), TinyCatalogue)  # port 0 = any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


@pytest.fixture
def client(server) -> CatalogueClient:
    return CatalogueClient(f"http://127.0.0.1:{server.server_port}")


def test_known_track_exists(client):
    assert client.has_track("3") is True


@pytest.mark.parametrize("track_id", ["99", "", "../catalogue/3", "3?x=1"])
def test_unknown_track_does_not_exist(client, track_id):
    assert client.has_track(track_id) is False


@pytest.mark.parametrize("track_id", ["broken", "slow"])
def test_error_or_slow_answer_means_unavailable(client, track_id):
    with pytest.raises(CatalogueUnavailable):
        client.has_track(track_id)


def test_stopped_catalogue_means_unavailable(server, client):
    server.shutdown()
    server.server_close()
    with pytest.raises(CatalogueUnavailable):
        client.has_track("3")
