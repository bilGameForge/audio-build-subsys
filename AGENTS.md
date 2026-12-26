# Agent instructions for audio-build

> **Bootstrap first.** Before using Game Factory tools in any game, read the [Game Factory Handbook](https://github.com/bilGameForge/game-factory-handbook#readme) and its [agent instructions](https://github.com/bilGameForge/game-factory-handbook/blob/main/AGENTS.md). Use its catalog to select tools, then follow the local setup instructions.

<!-- game-skills:start -->
## Game skills: everything stays coordinated

This applies to people and AI agents alike. Skills for this game factory live in [game-skills](https://github.com/bilGameForge/game-skills). Planned skills: `generate-game-audio` and `paid-generation-safety`.

When you change a command, flag, format, paid behaviour or workflow here, update the skills that describe it in [game-skills](https://github.com/bilGameForge/game-skills) and this repo's [handbook](https://github.com/bilGameForge/game-factory-handbook) page in the same working session. If you cannot, write "game-skills update needed" or "Handbook update needed" in your pull request or checkpoint.

Check the [skill catalog](https://github.com/bilGameForge/game-skills/blob/HEAD/docs/CATALOG.md) before writing a new skill. New game skills go in game-skills, not here.
<!-- game-skills:end -->

## Keep a full record of everything built

- Never discard a `.audio.json` sidecar, `audio.lock.json`, `usage.jsonl`, `history.jsonl` or the
  `audio/` folder beside them.
  When you copy, move or save audio, take its sidecar with it.
- Every code path that writes an audio file must call `archived()` (`core/generate.py`), and
  every paid call must call `UsageLedger.record()` with the prompt, failed calls included, and keep
  any audio it returns with `UsageLedger.keep_audio()`.
- Paid test or trial output goes to a permanent folder, never only to a temporary one. Live
  tests do this through `tests/live/conftest.py` (default `~/audio-build-samples/`).
- This repository is public: do not commit archives, ledgers or machine names.

## Keep the Game Factory Handbook current

This repo is part of the Game Factory ecosystem, documented in the [Game Factory Handbook](https://github.com/bilGameForge/game-factory-handbook). When you change this repo's **purpose, CLI or entry points, status (for example released, published, renamed, made private), or its integration with other ecosystem repos**, update this repo's page in the handbook (`handbook/02-repos/<repo-id>.md`) and its entry in `catalog/repos.json`, in the same working session, and note it in your checkpoint. If you cannot edit the handbook from here, write the needed change in your checkpoint or hand-off under "Handbook update needed" so the orchestrator applies it. New repos: add a catalog entry, a page, and the README backlink (see the handbook's `docs/BACKLINK.md`). Never put secrets, build-host names or home-directory paths in handbook pages.

## Offline verification

Use `uv sync --locked --group dev` from the repository root. Run `scripts/verify.sh --tier unit` for focused tests and `scripts/verify.sh` for lint, types and the default offline suite. Leave AUDIO_BUILD_LIVE unset. Get authorization and a spending limit before running any paid test.

<!-- game-factory-handbook:start -->
## Game toolchain

Use the [handbook bootstrap](https://github.com/bilGameForge/game-factory-handbook/tree/main/bootstrap) to find related tools.
With Node 20+ installed, run this command from the parent of both checkouts.

`node game-factory-handbook/scripts/bootstrap.mjs status --repo audio-build-subsys`.
Run the commands below inside `audio-build-subsys`. Preserve local project instructions.

### Plan effects and preview a sound

With Python 3.10+ and uv, run these commands from this checkout. The plan previews a build without spending credits.

```sh
uv sync --locked --group dev
uv run audio-build plan examples/audio.toml
```

Without provider credentials the plan lists blocked assets. For a local test effect, choose an unused output path and run `uv run audio-build sfx blip --out click.wav`. Audition the result before importing it into the game. See [the quickstart](docs/quickstart.md) for provider setup and `ai-audio-pipeline` for Godot music wiring.

Agents should keep each audio file with its `.audio.json` sidecar and preserve the lockfile, ledgers and archive privately. Confirm the budget before paid builds.
<!-- game-factory-handbook:end -->
