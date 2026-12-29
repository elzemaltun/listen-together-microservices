from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_change_reaches_only_the_tabs_of_that_room():
    with(
        client.websocket_connect("/live/ASDFGH") as tab1,
        client.websocket_connect("/live/ASDFGH") as tab2,
        client.websocket_connect("/live/QWERTY") as tab3, 
    ):
        client.post("/rooms/ASDFGH/changed", json={"text": "hello"})
        client.post("/rooms/QWERTY/changed", json={"text": "bye"})

        assert tab1.receive_json()["text"] == "hello"
        assert tab2.receive_json()["text"] == "hello"
        assert tab3.receive_json()["text"] == "bye"        
    
