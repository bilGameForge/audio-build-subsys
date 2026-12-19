# Purpose

audio-build gives coding agents and people one way to make game and app audio: music, songs,
stingers, ambience, sound effects and speech.

## Goals

- **One core, three surfaces.** The CLI, the MCP server and the Python library behave the same.
- **No surprise spending.** A build is planned for free, paid calls are estimated before they are
  made, and budgets and call limits stop a looping agent.
- **A permanent record.** Every file has a `.audio.json` sidecar, and every paid call is written
  down, failed ones included.
- **Works offline where it can.** Procedural sound effects need no key and no network.

## Not goals

- Live streaming music and Flow Music are not part of v1.
- It does not choose a fallback provider after you ask for one by name.

## Status

Version 0.1.0. `lyria-vertex` has not been verified against the live service.
See [Testing](TESTING.md) and [Providers](providers.md).
