import { useState, useEffect } from "react";

import JoinScreen from "./components/JoinScreen.jsx";
import RoomScreen from "./components/RoomScreen.jsx";

export default function App() {
  const [me, setMe] = useState(null);
  const [room, setRoom] = useState(null);
  const [catalogue, setCatalogue] = useState([]); 
  const [error, setError] = useState(null); 
  const [connected, setConnected] = useState(false);

  
  useEffect(() => {
    // Load the catalogue when the page first opens, runs only once
    fetch("/catalogue").then((response) => response.json()).then((tracks) => setCatalogue(tracks));
  }, []);

  useEffect(() => {
  async function restore() {
    const saved = sessionStorage.getItem("session");
    if (!saved) return;                                  // first visit: show the join page
    const session = JSON.parse(saved);
    const response = await fetch(`/rooms/${session.code}`);   // GET, not join (join would give 409)
    if (response.status === 404) {                                  // room is gone
      sessionStorage.removeItem("session");
      return;
    }
    if (!response.ok) return; // the service is down but keep the session
    setMe(session.me);
    setRoom(await response.json());
  }
  restore();
  }, []);

  const roomCode = room ? room.code : null;
  
  useEffect(() => {
    if (!roomCode) return;
    let ws; // the current connection (a new one after every reconnect)
    let retryTimer; // the waiting "try again" timer
    function connect() {
      ws = new WebSocket(`ws://${window.location.host}/live/${roomCode}`);
      ws.onopen = async () => {
        setConnected(true);
        const response = await fetch('/rooms/${roomCode}');
        if (response.ok) setRoom(await response.json());
      };
      ws.onclose = () => {
        setConnected(false);
        retryTimer = setTimeout(connect, 1000); // connection lost: try again in 1s
      };
      ws.onmessage = (event) => {
        const message = JSON.parse(event.data);
        if (message.type === "room_updated") {
          setRoom(message.room);
        }
      };
    }

    connect();

    return() => {
      clearTimeout(retryTimer) //we left the room: cancel a waiting retry
      ws.onclose = null; // closing on purpose: don't reconnect
      ws.close();
    };
  }, [roomCode]);



  async function createRoom(username) {
    const response = await fetch("/rooms", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ username }),
    });
    const data = await response.json();
    if (!response.ok) {
      setError(data.detail);
      return;
    }
    setError(null);
    setMe(username);
    setRoom(data);
    sessionStorage.setItem("session", JSON.stringify({ code: data.code, me: username }));
  }

  async function joinRoom(code, username) {
    const response = await fetch(`/rooms/${code}/join`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ username }),
    });
    const data = await response.json();
    if (!response.ok) {
      // if usrname is already taken show an error msg
      setError(data.detail);
      return;
    }
    setError(null);
    setMe(username);
    setRoom(data);
    sessionStorage.setItem("session", JSON.stringify({ code: data.code, me: username }));
  }


  async function send(path, body){
    const response = await fetch(`/rooms/${room.code}/${path}`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: body ? JSON.stringify(body) : undefined,
    });
    const data = await response.json();
    if (!response.ok) {
      // keep the current room and show what went wrong
      setError(data.detail);
      return;
    }
    setError(null);
    setRoom(data);
  }

  const actions = {
    addToQueue: (trackId) => send("queue", { track_id: trackId }),
    removeFromQueue: async (trackId) => {
      const response = await fetch(`/rooms/${room.code}/queue/?track_id=${trackId}`, { method: "DELETE" }); 
      if (response.ok) { setRoom(await response.json());}},
    play: () => send("play"),
    pause: () => send("pause"),
    skip: () => send("skip"),
    voteSkip: () => send("vote-skip", { username: me }),
    trackEnded: () => send("track-ended", {
      track_id: room.playback.track_id,
      updated_at: room.playback.updated_at,
    })
  };

  if (!room) {
    return <JoinScreen onCreate={createRoom} onJoin={joinRoom} error={error} />;
  }

  return (
    <RoomScreen
      room={room}
      catalogue={catalogue}
      me={me}
      connected={connected}
      error={error}
      actions={actions}
    />
  );
}
