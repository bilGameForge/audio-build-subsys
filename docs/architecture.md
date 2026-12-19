# Architecture

![Architecture overview](assets/diagrams/architecture.svg)

The CLI (`cli.py`), MCP server (`mcp_server.py`) and Python library (`api.py`) all call the same
core. Providers are adapters that turn a request into raw audio; they share one protocol
(`providers/base.py`) and are loaded only when used.

## One generation

![Generate pipeline](assets/diagrams/generate-flow.svg)

1. **Route.** `core/router.py` uses the provider you named, or the first healthy one that supports
   everything the request needs.
2. **Reserve.** Output paths are resolved first, so a name clash costs nothing. The estimate is then
   checked against the budget and call limits.
3. **Call.** For a paid provider the ledger records the call and keeps the returned audio.
4. **Finish.** `core/post.py` trims, loops, normalizes loudness and encodes.
5. **Save.** The audio and its sidecar are written together, or neither is.
6. **Archive.** The record is appended to `history.jsonl`.

## Manifest builds

`core/build.py` reads `audio.toml`, plans for free, then builds only the assets whose inputs have
changed. `audio.lock.json` records what was built.

## Where things live

| Path | Holds |
|---|---|
| `src/audio_build/core/` | Routing, budget, post-processing, provenance, usage ledger, builds |
| `src/audio_build/providers/` | One module per provider and the registry |
| `src/audio_build/assist/` | Prompt drafting and audio review |
| `tests/` | Unit, contract, integration, system, security, stress and live tests |

See [Providers](providers.md) for what each one supports.
