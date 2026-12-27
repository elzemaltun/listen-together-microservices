# Listen Together: Report

## 1. Analysis

**The problem.** Friends in different places want to listen to the same music at the same time, and choose it
together.

**The words we use**

| Word | Meaning |
|---|---|
| Room | The place where people listen together |
| Participant | A person in a room |
| Track | A song |
| Catalogue | The list of all songs |
| Queue | The songs that will play next |
| Playback | The current song, its position, and whether it is playing or paused |
| Skip vote | A participant's wish to skip the current song. More than half of the participants must vote |

**What happens in the app.** Room created, participant joined, track added, track removed, playback started,
playback paused, skip vote cast, track skipped, track ended.

**How we divided the backend.** We asked which things must change together.

- **Rooms:** when a vote skips a song, the votes, the queue and the playback all change at once, so they stay
  together. This is the most important part of the app, because it has all the rules.
- **Catalogue:** the list of songs does not change when something happens in a room.
- **Live updates:** sending changes to the browsers has no music rules.

Each part becomes one microservice. We did not make a separate voting service, because it would need the queue
and the playback for every skip.

## 2. Design

**The rooms service** uses the hexagonal architecture (ports and adapters). The rules of a room are in the middle and know
nothing about HTTP, databases or other services. A *port* says what goes in or out of the application. An *adapter*
connects a port to a real technology.

```
Browser --> REST API --> [ RoomService methods ] --> Room (the rules)
            adapter          port (in)
                                 |
                                 +--> [ get, save, exists ] <-- MongoDB, memory
                                 |        port (out)            adapters
                                 |
                                 +--> [ has_track ] <-- catalogue client, fake catalogue (tests)
                                          port (out)    adapters
```

| Port | Direction | What it is for |
|---|---|---|
| Methods of `RoomService` | in | What others can ask: create a room, join, add a track, play, vote |
| `get`, `save`, `exists` | out | A place to keep the rooms |
| `has_track` | out | Someone who knows whether a track exists |

An adapter can be replaced without changing the rules. For example, the tests keep the rooms in memory instead of MongoDB.
