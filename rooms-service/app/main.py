"""Entry point: builds the FastAPI app and wires the layers together."""

import os
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.infrastructure import rooms
from app.realtime import ws
from app.infrastructure.catalogue_client import CatalogueClient
from app.application.rooms import RoomService
from app.infrastructure.memory import InMemoryRoomStore
from app.infrastructure.mongo import MongoRoomStore
from app.realtime.connections import ConnectionManager
from app.realtime.changes import push_room_changes

def create_store(mongo_url: str | None) -> InMemoryRoomStore | MongoRoomStore:
    # MONGO_URL set (e.g. in Docker Compose) -> MongoDB; not set -> in memory (tests, quick runs)
    if mongo_url:
        return MongoRoomStore(mongo_url)
    return InMemoryRoomStore()


def create_app(catalogue=None) -> FastAPI:
    # catalogue: tests pass a fake one, so they don't need catalogue-service
    if catalogue is None:
        catalogue = CatalogueClient(os.environ.get("CATALOGUE_URL", "http://127.0.0.1:8001"))
    mongo_url = os.environ.get("MONGO_URL")
    manager = ConnectionManager()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        #Code before "yield" runs when the server starts; code after it when the server stops
        listener = None
        if mongo_url:
            manager.pushed_by_database = True
            listener = asyncio.create_task(push_room_changes(mongo_url, manager))
        yield
        if listener:
            listener.cancel()

    app = FastAPI(title="Listening Rooms", lifespan=lifespan)
    app.state.connection_manager = manager

    # Build the layers bottom-up: storage -> service. The API layer reads
    # the service from app.state (see get_room_service in infrastructure/rooms.py).
    app.state.room_service = RoomService(create_store(mongo_url), catalogue)

    app.include_router(rooms.router)
    app.include_router(ws.router)

    @app.get("/")
    def hello() -> dict:
        return {"message": "Listening Rooms backend is running"}

    return app


app = create_app()
