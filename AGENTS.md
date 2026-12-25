# Agent instructions for audio-build

<!-- game-skills:start -->
## Game skills: everything stays coordinated

This applies to people and AI agents alike. Skills for this game factory live in [game-skills](https://github.com/bsommers/game-skills). Planned skills: `generate-game-audio` and `paid-generation-safety`.

When you change a command, flag, format, paid behaviour or workflow here, update the skills that describe it in [game-skills](https://github.com/bsommers/game-skills) and this repo's [handbook](https://github.com/bsommers/game-factory-handbook) page in the same working session. If you cannot, write "game-skills update needed" or "Handbook update needed" in your pull request or checkpoint.

Check the [skill catalog](https://github.com/bsommers/game-skills/blob/HEAD/docs/CATALOG.md) before writing a new skill. New game skills go in game-skills, not here.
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

This repo is part of the Game Factory ecosystem, documented in the [Game Factory Handbook](https://github.com/bsommers/game-factory-handbook). When you change this repo's **purpose, CLI or entry points, status (for example released, published, renamed, made private), or its integration with other ecosystem repos**, update this repo's page in the handbook (`handbook/02-repos/<repo-id>.md`) and its entry in `catalog/repos.json`, in the same working session, and note it in your checkpoint. If you cannot edit the handbook from here, write the needed change in your checkpoint or hand-off under "Handbook update needed" so the orchestrator applies it. New repos: add a catalog entry, a page, and the README backlink (see the handbook's `docs/BACKLINK.md`). Never put secrets, build-host names or home-directory paths in handbook pages.
