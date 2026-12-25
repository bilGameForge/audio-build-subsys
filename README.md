![audio-build](docs/assets/logo.svg)

# audio-build

> **Part of the Game Factory ecosystem** — see the [Game Factory Handbook](https://github.com/bsommers/game-factory-handbook) ([this repo's page](https://github.com/bsommers/game-factory-handbook/blob/HEAD/handbook/02-repos/audio-build-subsys.md)) for how this repo fits with the others.

Music, sound effects and speech for your project. AI coding agents and people use the same core
three ways: the `audio-build` CLI, the `audio-build-mcp` server and the `audio_build` Python
library.

Project site: <https://bsommers.github.io/audio-build-subsys/>

## Quick start

```bash
git clone https://github.com/bsommers/audio-build-subsys
cd audio-build-subsys
uv sync                                               # offline features; no key needed
uv run audio-build sfx blip --out click.wav           # free
uv run audio-build plan examples/audio.toml           # free preview of a paid build
```

For Google's models, install the extra and set a key (see the
[quickstart](docs/quickstart.md)):

```bash
uv sync --python 3.13 --extra lyria
uv run audio-build music "Calm forest morning, gentle strings" --max-cost 0.25 --out forest.wav
```

## Providers

| ID | Kinds | Needs |
|---|---|---|
| `lyria` | song, music, stinger, ambience | `GEMINI_API_KEY` |
| `gemini-tts` | speech | `GEMINI_API_KEY` |
| `procedural` | retro sfx | nothing |
| `omni-sfx` | realistic sfx, only when asked | `GEMINI_API_KEY`, `ffmpeg` |
| `lyria-vertex` | music, ambience, only when asked (unverified live) | Google Cloud project and ADC |
| `fake` | all, for tests; off by default | nothing |

## Money and records

Builds can be previewed free, requests can be capped with `--max-cost`, and each process has a call
limit. The monthly allowance only warns. Every file gets a `.audio.json` sidecar, and every paid
call is recorded in `~/.local/share/audio-build/`; back that folder up.
[Details](docs/subsystems/records-and-costs.md).

Google output carries a SynthID watermark. Check [licensing](docs/licensing.md) before shipping.

## Documentation

| For | Start here |
|---|---|
| Users | [Quickstart](docs/quickstart.md), [How-to](docs/how-to.md), [Providers](docs/providers.md) |
| System and operations | [Running](docs/running.md), [Architecture](docs/architecture.md), [MCP server](docs/subsystems/mcp-server.md) |
| Developers | [Developer guide](docs/developer.md), [Python API](docs/subsystems/python-api.md), [Testing](docs/TESTING.md) |

The [documentation index](docs/README.md) lists everything.


<!-- game-factory-handbook:start -->
## Game toolchain

Use the [handbook bootstrap](https://github.com/bsommers/game-factory-handbook/tree/HEAD/bootstrap) to find related tools.
From the workspace containing both checkouts, run
`node game-factory-handbook/scripts/bootstrap.mjs status --repo audio-build-subsys`.
Run the commands below inside `audio-build-subsys`. Preserve local project instructions.

### Plan effects and preview a sound

With Python 3.10+ and uv, run these commands from this checkout. The plan previews a build without spending credits.

```sh
uv sync
uv run audio-build plan examples/audio.toml
```

For a local test effect, choose an unused output path and run `uv run audio-build sfx blip --out click.wav`. Audition the result before importing it into the game. See [the quickstart](docs/quickstart.md) for provider setup and `ai-audio-pipeline` for Godot music wiring.

Agents should keep each audio file with its `.audio.json` sidecar and preserve the lockfile, ledgers and archive privately. Confirm the budget before paid builds.
<!-- game-factory-handbook:end -->
